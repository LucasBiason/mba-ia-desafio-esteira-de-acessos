import { defineConfig } from "@playwright/test";
import { mkdirSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repository = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const destination = resolve(
  process.env.NIMBUS_QA_EVIDENCIAS ?? mkdtempSync(join(tmpdir(), "nimbus-qa-")),
);
if (destination === repository || destination.startsWith(repository + "/")) {
  throw new Error("Escolha um diretório de evidências externo ao repositório.");
}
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
