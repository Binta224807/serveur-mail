import { expect, test } from "@playwright/test";

/**
 * E2E : connexion à la plateforme d'administration et au webmail,
 * envoi Alice → Bob, lecture côté Bob — contre la stack Docker locale.
 */

const PLATFORM = { email: "admin@platform.local", password: "Admin1234!local" };
const ALICE = { email: "alice@example.test", password: "Test1234!local" };
const BOB = { email: "bob@example.test", password: "Test1234!local" };

async function platformLogin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.fill("#email", PLATFORM.email);
  await page.fill("#password", PLATFORM.password);
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("Plateforme d'administration", () => {
  test("connexion admin → tableau de bord", async ({ page }) => {
    await platformLogin(page);
    await expect(page.getByRole("heading", { name: /tableau de bord/i }))
      .toBeVisible();
  });

  test("la page domaines liste example.test", async ({ page }) => {
    await platformLogin(page);
    await page.goto("/domains");
    await expect(page.getByText("example.test").first()).toBeVisible();
  });

  test("accès API protégé sans token", async ({ request }) => {
    const res = await request.get("/api/domains/");
    expect(res.status()).toBe(401);
  });
});

test.describe("Webmail", () => {
  async function mailLogin(
    page: import("@playwright/test").Page,
    account: { email: string; password: string },
  ) {
    await platformLogin(page);
    await page.goto("/webmail");
    await page.getByPlaceholder(/@example.test/).fill(account.email);
    await page.getByPlaceholder("Mot de passe").fill(account.password);
    await page.getByRole("button", { name: "Ouvrir la boîte" }).click();
    // Dossiers chargés = connexion JMAP réussie
    await expect(page.getByText("Inbox").first()).toBeVisible({
      timeout: 15000,
    });
  }

  test("envoi d'un message d'Alice à Bob", async ({ page }) => {
    const subject = `E2E test ${Date.now()}`;

    await mailLogin(page, ALICE);
    await page.getByRole("button", { name: "Nouveau" }).click();
    await page.fill("#to", BOB.email);
    await page.fill("#subject", subject);
    await page.getByPlaceholder("Votre message…").fill("Corps du test E2E");
    await page.getByRole("button", { name: "Envoyer" }).click();
    await expect(page.getByPlaceholder("Votre message…")).not.toBeVisible();

    // Basculer sur la boîte de Bob
    await page.getByText(/changer de boîte/).click();
    await page.getByPlaceholder(/@example.test/).fill(BOB.email);
    await page.getByPlaceholder("Mot de passe").fill(BOB.password);
    await page.getByRole("button", { name: "Ouvrir la boîte" }).click();
    await expect(page.getByText("Inbox").first()).toBeVisible({
      timeout: 15000,
    });

    await expect(page.getByText(subject).first()).toBeVisible({ timeout: 15000 });
  });

  test("recherche dans la boîte", async ({ page }) => {
    await mailLogin(page, BOB);
    await page.getByPlaceholder("Rechercher…").fill("E2E");
    await expect(page.getByText(/E2E test/).first()).toBeVisible({
      timeout: 15000,
    });
  });
});
