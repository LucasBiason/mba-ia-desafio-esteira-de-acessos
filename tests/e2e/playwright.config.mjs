import { defineConfig } from "@playwright/test";
import { mkdirSync, mkdtempSync } from "node:fs";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const localRuns = fileURLToPath(new URL("../evidencias/execucoes/", import.meta.url));
mkdirSync(localRuns, { recursive: true });
const destination = resolve(
  process.env.NIMBUS_QA_EVIDENCIAS ?? mkdtempSync(join(localRuns, "qa-")),
);
mkdirSync(destination, { recursive: true });

export default defineConfig({
  testDir: "./cases",
  outputDir: join(destination, "resultados"),
  reporter: [
    ["list"],
    ["json", { outputFile: join(destination, "resultado.json") }],
  ],
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 240_000,
  expect: { timeout: 15_000 },
  use: {
    browserName: "chromium",
    baseURL: process.env.NIMBUS_QA_FRONTEND ?? "http://127.0.0.1:18086",
    viewport: { width: 1440, height: 1000 },
    actionTimeout: 15_000,
    navigationTimeout: 30_000,
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
});
