import { defineConfig, devices } from "@playwright/test";

/**
 * Tests E2E contre la stack Docker locale (nginx sur :8080).
 * Prérequis : `docker compose up -d` + migrations + seed_test_data.
 */
export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 60_000,
  retries: 0,
  workers: 1,
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:8080",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
});
