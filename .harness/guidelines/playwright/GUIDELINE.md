---
name: guideline-playwright
stack: playwright
tipo: guideline
based_on: Spec-Driven Development + harness engineering; convencoes atuais via Context7 (/microsoft/playwright)
---

# Guideline tecnico: Playwright (E2E / BDD)

How-to tecnico para implementar e validar testes end-to-end com Playwright a partir
dos criterios de aceite de uma spec. Consumido por implement-feature/evaluate para
escrever/checar codigo do jeito certo nesta stack. Codigo de exemplo E permitido aqui
(diferente de specs/contratos, que nunca contem codigo real de aplicacao).

## Visao geral / Quando aplicar

Aplique este guideline quando a tarefa envolver:

- Traduzir criterios de aceite (Given/When/Then) em testes E2E automatizados.
- Validar fluxos de usuario reais em navegador (Chromium, Firefox, WebKit).
- Cobrir regressao visual (screenshots) e comportamento cross-browser.
- Rodar suites via CLI (`npx playwright test`) em local e CI.

Nao aplique para: testes unitarios de logica pura (use o runner de unidade da stack),
testes de contrato de API isolados (use um cliente HTTP/contract test), ou automacao de
navegador que nao seja verificacao de aceite (scraping, RPA).

Regra de escopo: um teste E2E valida UM criterio de aceite observavel pelo usuario. Se o
criterio nao e observavel na UI/rede, ele nao pertence a esta camada.

## Convencoes

Estrutura de diretorios sugerida:

```
tests/
  e2e/
    <feature>/
      <criterio-em-kebab-case>.spec.ts
  fixtures/
    test-base.ts          # test.extend com POMs e dados
  pages/
    <feature>.page.ts     # Page Object Model, um por tela/fluxo
  support/
    seed.ts               # setup de dados / storage state
playwright.config.ts
```

Nomeacao:

- Um arquivo `.spec.ts` por criterio de aceite ou grupo coeso de cenarios.
- `test('<criterio de aceite em linguagem de negocio>')` — o titulo do teste descreve o
  comportamento esperado, nao o mecanismo.
- Page Objects em `PascalCase` com sufixo `Page` (ex.: `CheckoutPage`), um por arquivo.
- IDs de teste no HTML via `data-testid` (atributo padrao do `getByTestId`); nunca acople
  a classes CSS ou estrutura de DOM.

TypeScript e o alvo primario. `strict: true`, sem `any`, `await` explicito em toda acao e
assercao. Nada de `page.waitForTimeout` fixo — o auto-wait cobre isso.

Idioma: titulos de teste e steps podem espelhar o dominio (pt-BR se a spec for pt-BR);
identificadores de codigo em ingles.

## Padroes

### 1. Locators resilientes (user-facing)

Prefira atributos que o usuario ve (role, label, texto, placeholder). CSS/XPath sao
frageis a mudancas de DOM. Ordem de preferencia: role > label > placeholder > text >
testId > CSS (ultimo recurso).

```ts
// Bom: resiliente a mudancas de estrutura
await page.getByRole("button", { name: "Finalizar compra" }).click();
await page.getByLabel("E-mail").fill("user@example.com");
await page.getByPlaceholder("Buscar produtos").fill("teclado");
await page.getByTestId("cart-summary"); // quando nao ha semantica user-facing

// Evite: quebra quando o designer muda a marcacao
await page.locator(".btn.btn-primary > span:nth-child(2)").click();
```

### 2. Chaining e filtering (alvo preciso)

Encadeie e filtre em vez de escrever seletores complexos.

```ts
const produto = page.getByRole("listitem").filter({ hasText: "Produto 2" });
await produto.getByRole("button", { name: "Adicionar ao carrinho" }).click();
await expect(produto).toHaveCount(1);
```

### 3. Web-first assertions (auto-retry)

Use as assercoes de `expect` do runner — elas re-avaliam ate a condicao bater ou estourar
o timeout. Nunca faca leitura sincrona seguida de `expect(bool)`.

```ts
// Bom: espera e re-tenta automaticamente
await expect(page.getByText("Pedido confirmado")).toBeVisible();
await expect(page.locator(".status")).toHaveText("Enviado");
await expect(page).toHaveURL(/\/pedido\/\d+/);

// Ruim: le uma vez, corrida de tempo, teste flaky
expect(await page.getByText("Pedido confirmado").isVisible()).toBe(true);
```

### 4. Criterio de aceite -> test.step (rastreabilidade)

Mapeie Given/When/Then em `test.step` para o relatorio contar a historia do criterio.

```ts
import { test, expect } from "@playwright/test";

test("usuario finaliza compra com cartao valido", async ({ page }) => {
  await test.step("Given: carrinho com um item", async () => {
    await page.goto("/carrinho");
    await expect(page.getByRole("listitem")).toHaveCount(1);
  });

  await test.step("When: paga com cartao valido", async () => {
    await page.getByLabel("Numero do cartao").fill("4242424242424242");
    await page.getByRole("button", { name: "Pagar" }).click();
  });

  await test.step("Then: ve confirmacao do pedido", async () => {
    await expect(page.getByText("Pedido confirmado")).toBeVisible();
    await expect(page).toHaveURL(/\/pedido\/\d+/);
  });
});
```

### 5. Page Object Model (reuso)

Encapsule interacoes de uma tela num POM; o teste fica declarativo. Um POM por arquivo.

```ts
// pages/login.page.ts
import { type Page, type Locator } from "@playwright/test";

export class LoginPage {
  private readonly email: Locator;
  private readonly senha: Locator;
  private readonly entrar: Locator;

  constructor(private readonly page: Page) {
    this.email = page.getByLabel("E-mail");
    this.senha = page.getByLabel("Senha");
    this.entrar = page.getByRole("button", { name: "Entrar" });
  }

  async goto(): Promise<void> {
    await this.page.goto("/login");
  }

  async login(email: string, senha: string): Promise<void> {
    await this.email.fill(email);
    await this.senha.fill(senha);
    await this.entrar.click();
  }
}
```

### 6. Fixtures customizadas (setup/teardown)

Estenda o `test` base para injetar POMs e dados prontos, com limpeza pos-uso.

```ts
// fixtures/test-base.ts
import { test as base } from "@playwright/test";
import { LoginPage } from "../pages/login.page";

type Fixtures = { loginPage: LoginPage };

export const test = base.extend<Fixtures>({
  loginPage: async ({ page }, use) => {
    const loginPage = new LoginPage(page);
    await loginPage.goto();
    await use(loginPage);
    // teardown aqui, se necessario
  },
});
export { expect } from "@playwright/test";
```

Credenciais de teste vem de variaveis de ambiente (`process.env`), nunca hardcoded.
Reaproveite autenticacao via `storageState` para nao logar em todo teste.

### 7. Screenshots e regressao visual

Regressao visual usa `toHaveScreenshot` (apenas no runner de teste); ele espera duas
capturas consecutivas identicas antes de comparar. Desative animacoes e mascare regioes
volateis (datas, avatares).

```ts
await page.goto("/dashboard");
await expect(page).toHaveScreenshot("dashboard.png", {
  animations: "disabled",
  mask: [page.getByTestId("current-time")],
  maxDiffPixelRatio: 0.02,
});
```

Screenshot de diagnostico (nao assertivo, para artefato/CI):

```ts
await page.screenshot({ path: "artifacts/checkout-erro.png", fullPage: true });
```

Baselines de screenshot ficam versionados junto ao teste. Atualize com
`npx playwright test --update-snapshots` apenas quando a mudanca visual for intencional.

### 8. Browser real via CLI

```bash
# Instalar navegadores (com dependencias de SO em CI)
npx playwright install --with-deps

# Rodar toda a suite (headless)
npx playwright test

# Um arquivo / filtro por titulo
npx playwright test tests/e2e/checkout/finaliza-compra.spec.ts
npx playwright test -g "cartao valido"

# Navegador especifico (projeto do config)
npx playwright test --project chromium
npx playwright test --project webkit --project firefox

# Ver o navegador (headed) e depurar passo a passo
npx playwright test --headed
npx playwright test --debug        # Playwright Inspector
npx playwright test --ui           # modo interativo (UI mode)

# Relatorio HTML e trace
npx playwright show-report
npx playwright show-trace trace.zip

# Gerar teste a partir de interacao real (ponto de partida, nao produto final)
npx playwright codegen https://exemplo.local
```

Config minima com trace/screenshot em falha e projetos cross-browser:

```ts
// playwright.config.ts
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  forbidOnly: !!process.env.CI, // barra test.only no CI
  retries: process.env.CI ? 2 : 0,
  reporter: [["html"], ["list"]],
  use: {
    baseURL: process.env.BASE_URL ?? "http://localhost:3000",
    trace: "on-first-retry", // trace so quando falha e re-tenta
    screenshot: "only-on-failure",
    video: "retain-on-failure",
  },
  expect: {
    timeout: 5000,
    toHaveScreenshot: { maxDiffPixelRatio: 0.02 },
  },
  projects: [
    { name: "chromium", use: { ...devices["Desktop Chrome"] } },
    { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    { name: "webkit", use: { ...devices["Desktop Safari"] } },
  ],
});
```

## Anti-padroes

- `page.waitForTimeout(2000)` para "esperar carregar". Use web-first assertions com
  auto-wait; sleeps fixos sao a causa numero um de flakiness.
- Seletores acoplados a DOM/CSS (`.nth-child`, XPath posicional, classes utilitarias).
  Preferir role/label/testId.
- `expect(await locator.isVisible()).toBe(true)` — leitura sincrona sem retry. Use
  `await expect(locator).toBeVisible()`.
- Um `.spec` gigante testando N criterios sem `test.step`. Quebra a rastreabilidade com a
  spec e dificulta diagnostico.
- Testes dependentes de ordem/estado compartilhado. Cada teste deve ser isolado
  (contexto de browser proprio, dados proprios).
- `test.only` esquecido (barre com `forbidOnly` no CI) e `test.skip` sem justificativa.
- Credenciais/URLs privadas hardcoded no teste (ver Seguranca).
- Screenshot assertivo sem `animations: 'disabled'` nem `mask` — baseline instavel gera
  falso positivo em toda run.
- Logica de negocio dentro do teste (calculos, condicionais complexos). O teste verifica
  comportamento observavel, nao reimplementa a aplicacao.

## Testes

Este guideline produz os proprios testes; a "meta-validacao" da suite:

- Cada criterio de aceite da spec tem ao menos um `test`/`test.step` correspondente
  (rastreabilidade 1:1 criterio -> cenario).
- Testes rodam verdes em headless E em ao menos um segundo engine (cross-browser) antes de
  serem considerados prontos.
- Sem flakiness: rode `npx playwright test --repeat-each=3` no cenario novo; se oscilar,
  corrija a causa (sleep, corrida, seletor) — nunca aumente timeout as cegas.
- Falhas produzem artefato util: trace `on-first-retry`, screenshot `only-on-failure`.
- Baselines de screenshot commitados e revisados; atualizacao so com `--update-snapshots`
  intencional.
- Rodada limpa em CI: `npx playwright install --with-deps` + `npx playwright test` com
  `forbidOnly` e `retries` de CI.

## Seguranca

- Sem segredos no codigo/baseline: credenciais de teste, tokens e URLs privadas vem de
  `process.env` / `.env` (gitignored). Nunca commitar `.env` nem storageState com token
  real de producao.
- Testes E2E rodam contra ambiente de teste/staging, nunca producao com dados reais.
- Dados sensiveis (PII, cartao) usam valores ficticios de teste; nunca dados de pessoa
  real em fixtures, titulos ou screenshots.
- Mascarar regioes com dado sensivel/volatil em screenshots (`mask: [...]`) para nao vazar
  em artefato de CI publico.
- `baseURL` e destinos vem de configuracao por ambiente, nunca hardcoded apontando para
  host interno especifico.
- Rede: o guia nao autoriza chamadas de rede fora do alvo sob teste; mocke integracoes de
  terceiros via `page.route` quando o criterio nao for sobre elas.
- Nao logar corpo de requisicao/resposta com token em relatorio ou trace publicado.

## Checklist

- [ ] Cada criterio de aceite mapeado para um `test` (ou `test.step`) rastreavel.
- [ ] Locators user-facing (role/label/placeholder/text/testId), sem CSS/XPath fragil.
- [ ] Assercoes web-first (`await expect(...)`), zero `waitForTimeout` fixo.
- [ ] POM por tela/fluxo (um por arquivo); teste declarativo, sem logica de negocio.
- [ ] Fixtures para setup/teardown e reuso de auth via storageState.
- [ ] Screenshots de regressao com `animations: 'disabled'` e `mask` para partes volateis.
- [ ] Config com projetos cross-browser, `trace: on-first-retry`, `screenshot: only-on-failure`.
- [ ] `forbidOnly` no CI; sem `test.only`; `test.skip` justificado.
- [ ] Sem segredos/PII/URL privada no codigo, baseline, titulo ou artefato.
- [ ] Suite verde em headless e em segundo engine; cenario novo passa em `--repeat-each=3`.
- [ ] Baselines commitados e atualizados so intencionalmente (`--update-snapshots`).
