import { expect, type Page, test } from "@playwright/test";

/**
 * DÉMO filmée : parcours complet de la plateforme.
 * Chaque test produit une vidéo .webm dans test-results/.
 * L'authentification plateforme est partagée via storageState (auth.setup.ts)
 * — seul Démo 01 refait le login visiblement.
 */

const PLATFORM = { email: "admin@platform.local", password: "Admin1234!local" };
const ALICE = { email: "alice@example.test", password: "Test1234!local" };
const BOB = { email: "bob@example.test", password: "Test1234!local" };

async function openMailbox(
  page: Page,
  account: { email: string; password: string },
) {
  await page.goto("/webmail");
  // Si une boîte est déjà ouverte (sessionStorage), la déconnecter
  const switchBox = page.getByText(/changer de boîte/);
  if (await switchBox.isVisible().catch(() => false)) await switchBox.click();
  await page.getByPlaceholder(/@example.test/).fill(account.email);
  await page.getByPlaceholder("Mot de passe").fill(account.password);
  await page.getByRole("button", { name: "Ouvrir la boîte" }).click();
  await expect(page.getByText("Boîte de réception").first()).toBeVisible({ timeout: 15000 });
}

test("Démo 01 — connexion administrateur", async ({ browser }) => {
  // Login explicite dans un contexte vierge (vidéo du vrai formulaire)
  const page = await browser.newPage({ storageState: undefined });
  await page.goto("/login");
  await page.fill("#email", PLATFORM.email);
  await page.fill("#password", PLATFORM.password);
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(page).toHaveURL("/");
  await expect(page.getByRole("heading", { name: /tableau de bord/i })).toBeVisible();
  await page.waitForTimeout(3000);
  await page.close();
});

test("Démo 02 — gestion des domaines", async ({ page }) => {
  await page.goto("/domains");
  await expect(page.getByText("example.test")).toBeVisible();
  await expect(page.getByText("domaine du service")).toBeVisible();
  // Déplier les instructions DNS (montre le TXT de vérification)
  await page.getByRole("button", { name: "DNS", exact: true }).first().click();
  await expect(page.getByText("_mailplatform-verify")).toBeVisible();
  await page.waitForTimeout(2500);
});

test("Démo 03 — création d'une boîte mail (synchro Stalwart)", async ({ page }) => {
  const local = `demo${Date.now() % 100000}`;
  await page.goto("/mailboxes");
  await page.getByPlaceholder("alice").fill(local);
  await page.locator("select").selectOption({ label: "@example.test" });
  await page.getByPlaceholder("Mot de passe").fill("Demo1234!pass");
  await page.getByRole("button", { name: "Créer" }).click();
  await expect(page.getByText(`${local}@example.test`)).toBeVisible();

  // Attendre la synchro Stalwart (✓ dans la colonne Synchro)
  for (let i = 0; i < 20; i++) {
    const row = page.getByRole("row", { name: new RegExp(local) });
    if ((await row.textContent())?.includes("✓")) break;
    await page.waitForTimeout(2000);
    await page.reload();
  }
  await expect(
    page.getByRole("row", { name: new RegExp(local) }),
  ).toContainText("✓", { timeout: 5000 });
});

test("Démo 04 — création d'un alias", async ({ page }) => {
  const alias = `contact${Date.now() % 100000}@example.test`;
  await page.goto("/aliases");
  await page.getByPlaceholder("info@example.test").fill(alias);
  await page.locator("select").selectOption({ label: "bob@example.test" });
  await page.getByRole("button", { name: "Créer" }).click();
  await expect(page.getByText(alias)).toBeVisible();
  await page.waitForTimeout(2000);
});

test("Démo 05 — gestion des utilisateurs", async ({ page }) => {
  const name = `gestionnaire${Date.now() % 100000}`;
  await page.goto("/users");
  await page.getByPlaceholder("Identifiant").fill(name);
  await page.getByPlaceholder("email@…").fill(`${name}@platform.test`);
  await page.getByPlaceholder("Mot de passe").fill("Manager1234!pass");
  await page.locator("select").selectOption({ label: "Gestionnaire de domaine" });
  await page.getByRole("button", { name: "Créer" }).click();
  await expect(page.getByText(`${name}@platform.test`)).toBeVisible();
  await page.waitForTimeout(2000);
});

test("Démo 06 — webmail : envoi, lecture, réponse, suppression", async ({ page }) => {
  const subject = `Démo ${Date.now()}`;

  // Alice écrit à Bob
  await openMailbox(page, ALICE);
  await page.getByRole("button", { name: "Nouveau" }).click();
  await page.fill("#to", BOB.email);
  await page.fill("#subject", subject);
  await page.getByPlaceholder("Votre message…").fill("Bonjour Bob, ceci est une démo.");
  await page.getByRole("button", { name: "Envoyer" }).click();
  await expect(page.getByPlaceholder("Votre message…")).not.toBeVisible();

  // Bob reçoit, lit, répond
  await page.getByText(/changer de boîte/).click();
  await page.getByPlaceholder(/@example.test/).fill(BOB.email);
  await page.getByPlaceholder("Mot de passe").fill(BOB.password);
  await page.getByRole("button", { name: "Ouvrir la boîte" }).click();
  await expect(page.getByText("Boîte de réception").first()).toBeVisible({ timeout: 15000 });
  await page.getByText(subject).first().click({ timeout: 15000 });

  await page.getByRole("button", { name: "Répondre" }).click();
  await page.getByRole("button", { name: "Envoyer" }).click();
  await expect(page.getByPlaceholder("Votre message…")).not.toBeVisible();

  // Bob supprime le message (déplacé vers la corbeille)
  await page.getByText(subject).first().click();
  await page.getByRole("button", { name: "Supprimer" }).click();
  await page.waitForTimeout(1500);

  // Alice reçoit la réponse
  await page.getByText(/changer de boîte/).click();
  await page.getByPlaceholder(/@example.test/).fill(ALICE.email);
  await page.getByPlaceholder("Mot de passe").fill(ALICE.password);
  await page.getByRole("button", { name: "Ouvrir la boîte" }).click();
  await expect(page.getByText(`Re: ${subject}`).first()).toBeVisible({ timeout: 20000 });
  await page.waitForTimeout(2000);
});

test("Démo 07 — sélection multiple et actions groupées", async ({ page }) => {
  await openMailbox(page, BOB);
  const checkboxes = page.locator('input[type="checkbox"]');
  // Garantir au moins 2 messages : Bob s'écrit à lui-même si besoin
  for (let i = 0; i < 3 && (await checkboxes.count()) < 3; i++) {
    await page.getByRole("button", { name: "Nouveau" }).click();
    await page.fill("#to", BOB.email);
    await page.fill("#subject", `Démo sélection ${Date.now()}`);
    await page.getByPlaceholder("Votre message…").fill("Message de démonstration.");
    await page.getByRole("button", { name: "Envoyer" }).click();
    await expect(page.getByPlaceholder("Votre message…")).not.toBeVisible();
    await page.waitForTimeout(3000);
    await page.getByTitle("Actualiser").click();
    await page.waitForTimeout(1500);
  }
  // Sélectionner les 2 premiers messages
  await checkboxes.nth(1).check();
  await checkboxes.nth(2).check();
  await expect(page.getByText(/sélectionné/)).toBeVisible();
  await page.waitForTimeout(1000);
  // Marquer comme lu
  await page.getByTitle("Marquer comme lu").click();
  await page.waitForTimeout(2000);
});

test("Démo 08 — mode sombre", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Mode sombre" }).click();
  await page.waitForTimeout(1500);
  await page.goto("/domains");
  await page.waitForTimeout(1500);
  await page.getByRole("button", { name: "Mode clair" }).click();
  await page.waitForTimeout(1500);
});
