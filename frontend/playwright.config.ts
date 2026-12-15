import { defineConfig, devices } from "@playwright/test";

/**
 * Tests E2E contre la stack Docker locale (nginx sur :8080).
 * Prérequis : `docker compose up -d` + migrations + seed_test_data.
 *
 * Le projet "setup" se connecte une fois et partage l'état (JWT en
 * localStorage) à tous les tests — évite de déclencher le throttling
 * anti brute-force de /api/auth/login (5 tentatives/minute).
 */
export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 90_000,
  retries: 0,
  workers: 1,
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:8080",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
    video: "on",
    launchOptions: { slowMo: 400 },
  },
  projects: [
    { name: "setup", testMatch: /.*\.setup\.ts/ },
    {
      name: "chromium",
      use: {
        ...devices["Desktop Chrome"],
        storageState: "tests/e2e/.auth/user.json",
      },
      dependencies: ["setup"],
    },
  ],
});
