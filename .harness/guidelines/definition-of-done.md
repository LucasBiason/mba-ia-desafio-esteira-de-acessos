# Definition of Done (DoD) e Command-Map de Qualidade

> Diretriz transversal do MiniBrain para fechamento de tarefas, features e releases. Define a regua tecnica inegociavel de "pronto" (DoD) e a interface executavel (Command-Map) para validacao deterministica stack-agnostica.

---

## 1. O Conceito de Done no SDD

No Spec-Driven Development, uma funcionalidade **NAO** esta pronta apenas porque o codigo foi escrito ou porque o agente de IA declarou sucesso. A conclusao de uma feature exige a aprovacao automatica e deterministica dos **5 Gates Canonicos de Qualidade** antes do commit final ou da abertura de PR.

---

## 2. Os 5 Gates Canonicos do Command-Map

Todo repositorio sob governanca do MiniBrain deve definir um mapa de comandos (Command-Map) que responda aos seguintes gates:

| Gate | Objetivo | Exemplo Node / TS | Exemplo Python | Criterio de Aprovacao |
| :--- | :--- | :--- | :--- | :--- |
| **1. Typecheck** | Verificacao estatica de tipos | `npm run typecheck` (`tsc --noEmit`) | `poetry run mypy src` | Exit code 0, zero erros de tipagem. |
| **2. Lint / Style** | Analise estatica e formatacao | `npm run lint` (`eslint`) | `poetry run ruff check .` | Exit code 0, sem violacoes bloqueantes. |
| **3. Test Suite** | Suite completa automatizada | `npm run test:all` | `poetry run pytest` | 100% dos testes verdes; sem skips ocultos; mock health <= 3. |
| **4. Build & Assets** | Compilacao + assets nao-codigo | `npm run build && node scripts/check-assets.js` | `poetry build` | Artefato gerado em `dist/`; templates e schemas presentes. |
| **5. Contract / AC** | Aceite funcional e contratos | `npm run test:e2e` / `evaluator` | `pytest tests/e2e` / `evaluator` | 100% dos ACs e contratos P0D validados. |

---

## 3. O Defeito Critico de Assets Nao-Codigo em `dist/`

Uma das classes mais traiçoeiras de defeito em projetos modernos ocorre quando a suite de testes roda diretamente sobre o codigo fonte (`src/`), mas o artefato final empacotado em `dist/` nao inclui arquivos estaticos nao-compilaveis:
- Templates de e-mail ou renderizacao (Handlebars, Jinja, EJS, HTML).
- Schemas JSON / OpenAPI embutidos.
- Arquivos de localizacao / i18n (`.json`, `.po`).
- Certificados e chaves publicas estaticas.

**Sintoma:** O typecheck passa, o lint passa, os testes unitarios passam, a aplicacao sobe e registra rotas, mas quebra violentamente em producao na primeira chamada que carrega o template.

**Regra Obrigatoria de Build no DoD:**
- O comando de build deve compilar o codigo e copiar explicitamente todos os assets estaticos para `dist/`.
- O Gate 4 deve inspecionar deterministicamente se os diretorios de templates e schemas foram replicados no `dist/`.

---

## 4. Banco Compartilhado e Concorrencia de Testes

Quando a suite de testes de integracao utiliza um banco de dados relacional compartilhado (ex.: container Postgres local):
- O runner de teste nao pode rodar workers paralelos desgovernados sobre os mesmos registros ou tabelas com truncate.
- Deve-se aplicar serializacao de testes (ex.: `--runInBand` no Jest/Vitest, `-n 1` no pytest-xdist) ou particionamento de banco por branch/worker (ex.: `resolve-env.sh` gerando DB por sufixo).

---

## 5. Wrapper Unico de Execucao (`run-gates`)

Recomenda-se que o repositorio mantenha um script wrapper canonico (ex.: `scripts/run-gates.sh` ou `scripts/run-gates.mjs` ou `make check`) que invoque os 5 gates em sequencia, abortando no primeiro erro (`fail-fast`):

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "==> [1/5] Typecheck..."
${CMD_TYPECHECK:-npm run typecheck}

echo "==> [2/5] Lint..."
${CMD_LINT:-npm run lint}

echo "==> [3/5] Test Suite..."
${CMD_TEST:-npm run test:all}

echo "==> [4/5] Build & Assets..."
${CMD_BUILD:-npm run build}
# Validacao de assets nao-codigo
if [ -d "src/templates" ] && [ ! -d "dist/templates" ]; then
    echo "ERRO CRITICO: src/templates existe mas nao foi copiado para dist/templates!"
    exit 1
fi

echo "==> [5/5] Quality Gates Aprovados com Sucesso!"
```

---

## 6. Integracao com as Skills do MiniBrain

- **`implement` (Step 6 — Final Verification):** Executa o command-map completo antes de finalizar o trabalho.
- **`evaluator` (Passo de Aceite):** Executa os gates deterministicos antes de prosseguir com os testes de tela e regressao.
- **`commit-push-pr`:** Exige que todos os gates do DoD estejam rigorosamente verdes antes de criar branch, commit ou Pull Request.
