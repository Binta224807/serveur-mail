import { expect, test as setup } from "@playwright/test";

/** Connexion unique partagée par tous les tests (JWT en localStorage). */
setup("authentification plateforme", async ({ page }) => {
  await page.goto("/login");
  await page.fill("#email", "admin@platform.local");
  await page.fill("#password", "Admin1234!local");
  await page.getByRole("button", { name: "Se connecter" }).click();
  await expect(page).toHaveURL("/");
  await page.context().storageState({ path: "tests/e2e/.auth/user.json" });
});
