#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const features = ["F01-esteira-de-acessos", "F02-painel-operacional"];
const gates = [
  ["starter preservado", "git", ["diff", "--exit-code", "9acdff9c08c2ad96c88c8c4a427e42e9c7823b4e", "--", "dados", "nimbus", "testes"]],
  ["PRD", "python3", [".harness/skills/sdd-prd/scripts/validate_prd.py", "docs/prd"]],
  ...features.map(feature => [feature, "python3", ["scripts/spec_lint.py", "--strict", "--require-template", "--project-root", ".", "--spec", `docs/specs/${feature}/spec.md`, "--plan", `docs/specs/${feature}/plan.md`]]),
  ["camadas Python", "python3", [".harness/guidelines/fastapi/scripts/check_layers.py", "esteira"]],
  ["lint Python", "uv", ["run", "--locked", "ruff", "check", "esteira"]],
  ["tipos Python", "uv", ["run", "--locked", "ty", "check", "esteira"]],
  ["suíte original do starter", "make", ["test-oficial"]],
  ["testes e cobertura Python", "make", ["test-backend"]],
  ["lint frontend", "npm", ["--prefix", "frontend", "run", "lint"]],
  ["tipos e build frontend", "npm", ["--prefix", "frontend", "run", "build"]],
  ["testes e cobertura frontend", "make", ["test-frontend"]],
  ["Compose", "make", ["config"]],
];

function run([name, command, args]) {
  console.log(`[gate] ${name}`);
  const result = spawnSync(command, args, { cwd: root, stdio: "inherit" });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(`${name}: ${result.signal ?? result.status}`);
}

const mode = process.argv.slice(2);
if (mode.some(arg => arg !== "--e2e")) {
  console.error("Uso: scripts/run-gates.mjs [--e2e]");
  process.exit(2);
}
const output = mkdtempSync(join(tmpdir(), "nimbus-build-"));
try {
  for (const gate of gates) run(gate);
  run(["distribuição Python", "uv", ["build", "--out-dir", output]]);
  run(["prompt no pacote", "python3", ["-c", `
import sys
from pathlib import Path
from zipfile import ZipFile
prompt = Path("esteira/config/prompts/ler_pedido.txt")
wheel, = Path(sys.argv[1]).glob("*.whl")
with ZipFile(wheel) as archive:
    assert archive.read(prompt.as_posix()) == prompt.read_bytes()
`, output]]);
  if (mode.includes("--e2e")) run(["QA integrado isolado", "make", ["test-e2e"]]);
  console.log("[gate] verificações executadas com sucesso.");
} catch (error) {
  console.error(`[gate] FALHOU: ${error.message}`);
  process.exitCode = 1;
} finally {
  rmSync(output, { recursive: true, force: true });
}
