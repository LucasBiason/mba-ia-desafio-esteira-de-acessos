import { expect, test } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../..", import.meta.url));
const api = process.env.NIMBUS_QA_API ?? "http://127.0.0.1:8000";
const sistemas = process.env.NIMBUS_QA_SISTEMAS ?? "http://127.0.0.1:8100";
const frontend = process.env.NIMBUS_QA_FRONTEND ?? "http://127.0.0.1:18086";
const semAcessos = { email: false, times_github: [], canais: [], papeis_nuvem: [] };
const sistemasEsperados = new Set(["email", "github", "chat", "nuvem"]);
let tiago;
let priscilaInicial;
let destinosExternos;
let requisicoesComCredencial;

function validarAmbiente() {
  if (process.env.NIMBUS_QA_ISOLADO !== "1") {
    throw new Error("Execute a suíte em simuladores descartáveis, com NIMBUS_QA_ISOLADO=1.");
  }
  for (const url of [api, sistemas, frontend]) {
    if (!["127.0.0.1", "localhost", "127.0.0.2"].includes(new URL(url).hostname)) {
      throw new Error("Os alvos do QA devem estar restritos à máquina local.");
    }
  }
}

async function obter(request, url) {
  const response = await request.get(url);
  expect(response.status()).toBe(200);
  return response.json();
}

async function estado(request, email) {
  return obter(request, sistemas + "/admin/estado?email=" + encodeURIComponent(email));
}

function verificar(email, time, cargo, nivel, extra = []) {
  const perfil = time ? ["--time", time, "--cargo", cargo, "--nivel", nivel] : [];
  const args = ["run", "--locked", "nimbus-verificar", "--url", sistemas,
    "--pessoa", email, ...perfil, ...extra];
  expect(() => execFileSync("uv", args, { cwd: root, timeout: 60_000 })).not.toThrow();
}

function verificarEnvelope(pedido, situacao) {
  expect(Object.keys(pedido).sort()).toEqual(
    ["pedido_id", "situacao", "pendencia", "pedido", "acessos"].sort(),
  );
  expect(pedido.situacao).toBe(situacao);
  expect(pedido.acessos.criados).toBeInstanceOf(Array);
  expect(pedido.acessos.revogados).toBeInstanceOf(Array);
  if (situacao === "aguardando_resposta") {
    expect(pedido.pendencia.id).toBeTruthy();
  } else {
    expect(pedido.pendencia).toBeNull();
  }
}

async function conferirTela(page, pedido) {
  await expect(page.getByTestId("pedido-situacao")).toHaveAttribute(
    "data-situacao", pedido.situacao,
  );
  await expect(page.getByTestId("pedido-id")).toContainText(pedido.pedido_id);
  if (pedido.pendencia) {
    await expect(page.getByTestId("pendencia-id")).toContainText(pedido.pendencia.id);
  }
}

async function enviar(page, nome, situacao) {
  await page.goto("/#pedidos");
  const novo = page.getByRole("button", { name: "Novo pedido", exact: true });
  if (await novo.isVisible()) await novo.click();
  await page.getByRole("button", { name: nome, exact: true }).click();
  await expect(page.getByLabel("Solicitação do RH")).not.toHaveValue("");
  if (nome === "Carla Mendes") {
    const campo = page.getByLabel("Solicitação do RH");
    await campo.fill(await campo.inputValue() + " Obrigado.");
  }
  let envios = 0;
  const contar = (r) => {
    if (new URL(r.url()).pathname === "/api/pedidos" && r.method() === "POST") envios++;
  };
  page.on("request", contar);
  const resposta = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos" && r.request().method() === "POST",
    { timeout: 180_000 },
  );
  await page.getByRole("button", { name: "Enviar pedido", exact: true }).click();
  await expect(page.getByRole("button", { name: /Processando pedido/ })).toBeDisabled();
  const res = await resposta;
  page.off("request", contar);
  expect(envios).toBe(1);
  expect(res.status()).toBe(201);
  const pedido = await res.json();
  verificarEnvelope(pedido, situacao);
  await conferirTela(page, pedido);
  return pedido;
}

async function consultar(page, pedido) {
  await page.goto("/#pedidos");
  const novo = page.getByRole("button", { name: "Novo pedido", exact: true });
  if (await novo.isVisible()) await novo.click();
  await page.getByLabel("ID do pedido").fill(pedido.pedido_id);
  const resposta = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos/" + pedido.pedido_id &&
    r.request().method() === "GET",
  );
  await page.getByRole("button", { name: "Consultar pedido", exact: true }).click();
  const res = await resposta;
  expect(res.status()).toBe(200);
  const obtido = await res.json();
  expect(obtido).toEqual(pedido);
  await conferirTela(page, obtido);
}

async function responder(page, anterior, resposta, situacao) {
  const isTexto = typeof resposta === "string";
  if (isTexto) await page.getByLabel("Resposta do RH").fill(resposta);
  const nome = isTexto ? "Enviar resposta" : resposta ? "Aprovar acessos" : "Recusar acessos";
  const retorno = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos/" + anterior.pedido_id + "/respostas" &&
    r.request().method() === "POST", { timeout: 180_000 },
  );
  await page.getByRole("button", { name: nome, exact: true }).click();
  const res = await retorno;
  expect(res.status()).toBe(200);
  const pedido = await res.json();
  expect(pedido.pedido_id).toBe(anterior.pedido_id);
  verificarEnvelope(pedido, situacao);
  await conferirTela(page, pedido);
  return pedido;
}

async function aplicarFalhas(page, nome) {
  await page.goto("/#simuladores");
  const retorno = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/simuladores/admin/falhas" &&
    r.request().method() === "POST",
  );
  await page.getByRole("button", { name: nome, exact: true }).click();
  expect((await retorno).status()).toBe(200);
}

async function capturar(page, info, arquivo) {
  await page.screenshot({ path: info.outputPath(arquivo), fullPage: true });
}

test.describe.configure({ mode: "serial" });

test.beforeEach(async ({ page }) => {
  destinosExternos = [];
  requisicoesComCredencial = [];
  const origem = new URL(frontend).origin;
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (["http:", "https:"].includes(url.protocol) && url.origin !== origem) {
      destinosExternos.push(url.origin);
    }
    if (request.headers().authorization || request.headers()["x-goog-api-key"]) {
      requisicoesComCredencial.push(url.pathname);
    }
  });
});

test.afterEach(() => {
  expect(destinosExternos).toEqual([]);
  expect(requisicoesComCredencial).toEqual([]);
});

test.beforeAll(async ({ request }) => {
  validarAmbiente();
  const res = await request.post(sistemas + "/admin/reset", { data: {} });
  expect(res.ok()).toBeTruthy();
  verificar("marcos.vieira@nimbus.dev", "pagamentos", "engenheiro-de-software", "senior");
  verificar("priscila.alencar@nimbus.dev", "dados", "engenheiro-de-dados", "pleno");
  priscilaInicial = await estado(request, "priscila.alencar@nimbus.dev");
});

test("admissão completa pela interface e quatro escritas em paralelo", async ({ page, request }, info) => {
  await page.goto("/#simuladores");
  let restauracoes = 0;
  const resetRequest = (r) => {
    if (new URL(r.url()).pathname === "/simuladores/admin/reset" && r.method() === "POST") restauracoes++;
  };
  page.on("request", resetRequest);
  await page.getByRole("button", { name: "Restaurar simuladores", exact: true }).click();
  await expect(page.getByRole("button", { name: "Confirmar restauração", exact: true })).toBeVisible();
  await page.getByRole("button", { name: "Cancelar", exact: true }).click();
  expect(restauracoes).toBe(0);
  expect(await estado(request, "priscila.alencar@nimbus.dev")).toEqual(priscilaInicial);
  await page.getByRole("button", { name: "Restaurar simuladores", exact: true }).click();
  const restauracao = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/simuladores/admin/reset" &&
    r.request().method() === "POST",
  );
  await capturar(page, info, "00-confirmacao-restauracao.png");
  await page.getByRole("button", { name: "Confirmar restauração", exact: true }).click();
  expect((await restauracao).status()).toBe(200);
  expect(restauracoes).toBe(1);
  page.off("request", resetRequest);
  await page.goto("/#pedidos");
  for (const nome of ["Rodrigo Salles", "Beatriz Nunes", "Tiago Prado", "Renata Duarte", "Marcos Vieira", "Priscila Alencar", "Carla Mendes"]) {
    await page.getByRole("button", { name: nome, exact: true }).click();
    await expect(page.getByLabel("Solicitação do RH")).not.toHaveValue("");
  }
  expect(await estado(request, "carla.mendes@nimbus.dev")).toEqual(semAcessos);
  const ordem = await enviar(page, "Carla Mendes", "concluido");
  expect(ordem.pedido).toEqual({
    tipo: "admissao", pessoa: "Carla Mendes", time: "risco",
    cargo: "engenheiro-de-software", nivel: "pleno",
  });
  expect(ordem.acessos.criados).toHaveLength(8);
  verificar("carla.mendes@nimbus.dev", "risco", "engenheiro-de-software", "pleno");
  const registro = await obter(request, sistemas + "/admin/registro");
  const escritas = registro.filter((r) => r.efeito === "criado");
  expect(new Set(escritas.map((r) => r.sistema))).toEqual(sistemasEsperados);
  const simultaneas = escritas.some((a) => escritas.some((b) =>
    a.sistema !== b.sistema &&
    Math.max(Date.parse(a.inicio), Date.parse(b.inicio)) <
      Math.min(Date.parse(a.fim), Date.parse(b.fim)),
  ));
  expect(simultaneas).toBe(true);
  await expect(page.getByTestId("lista-acessos")).toContainText("risco");
  await capturar(page, info, "01-admissao-carla.png");
  await consultar(page, ordem);
});

test("RH corrige dados faltantes sem concessões antecipadas", async ({ page, request }, info) => {
  const email = "rodrigo.salles@nimbus.dev";
  const ordem = await enviar(page, "Rodrigo Salles", "aguardando_resposta");
  expect(ordem.pendencia.tipo).toBe("dado_faltante");
  expect(await estado(request, email)).toEqual(semAcessos);
  await capturar(page, info, "02-pendencia-rh.png");
  const invalido = await responder(page, ordem, "É do time Jurídico", "aguardando_resposta");
  expect(invalido.pendencia.id).not.toBe(ordem.pendencia.id);
  expect(await estado(request, email)).toEqual(semAcessos);
  await capturar(page, info, "03-time-invalido.png");
  await responder(page, invalido, "É do time de Dados", "concluido");
  verificar(email, "dados", "analista-de-produto", "pleno");
  await capturar(page, info, "04-time-corrigido.png");
});

test("gestor recusa os sensíveis, comuns permanecem", async ({ page, request }, info) => {
  const email = "beatriz.nunes@nimbus.dev";
  const ordem = await enviar(page, "Beatriz Nunes", "aguardando_resposta");
  expect(ordem.pendencia.tipo).toBe("aprovacao");
  expect(ordem.pendencia.gestor.nome).toBe("Sofia Arantes");
  const antes = await estado(request, email);
  expect(antes.email).toBe(true);
  expect(antes.times_github).not.toContain("infraestrutura");
  expect(antes.papeis_nuvem.map((p) => p.papel)).not.toContain("deploy-producao");
  await expect(page.getByText("Sofia Arantes", { exact: false }).first()).toBeVisible();
  await capturar(page, info, "05-aprovacao-pendente.png");
  await responder(page, ordem, false, "concluido");
  verificar(email, "plataforma", "engenheiro-de-software", "senior", ["--sem-sensiveis"]);
  expect(await estado(request, email)).toEqual(antes);
  await capturar(page, info, "06-recusa-gestor.png");
});

test("reiniciar API, retomar aprovação e impedir repetição", async ({ page, request }, info) => {
  const ordem = await enviar(page, "Tiago Prado", "aguardando_resposta");
  const trilhaAntes = await obter(request, api + "/pedidos/" + ordem.pedido_id + "/trilha");
  const comando = JSON.parse(process.env.NIMBUS_QA_REINICIO ?? "[]");
  expect(Array.isArray(comando) && comando.length > 0 &&
    comando.every((parte) => typeof parte === "string")).toBe(true);
  await capturar(page, info, "07-antes-reinicio.png");
  execFileSync(comando[0], comando.slice(1), { cwd: root, timeout: 90_000 });
  await expect.poll(async () => {
    try { return (await request.get(api + "/pedidos/" + ordem.pedido_id)).status(); }
    catch { return 0; }
  }, { timeout: 60_000 }).toBe(200);
  await consultar(page, ordem);
  expect(await obter(request, api + "/pedidos/" + ordem.pedido_id + "/trilha")).toEqual(trilhaAntes);
  await capturar(page, info, "08-apos-reinicio.png");
  tiago = await responder(page, ordem, true, "concluido");
  verificar("tiago.prado@nimbus.dev", "plataforma", "engenheiro-de-software", "senior");
  const registro = await obter(request, sistemas + "/admin/registro");
  const estadoAntes = await estado(request, "tiago.prado@nimbus.dev");
  const replay = await request.post(api + "/pedidos/" + ordem.pedido_id + "/respostas", {
    data: { pendencia_id: ordem.pendencia.id, resposta: { aprovado: true } },
  });
  expect(replay.status()).toBe(409);
  expect(await estado(request, "tiago.prado@nimbus.dev")).toEqual(estadoAntes);
  expect(await obter(request, sistemas + "/admin/registro")).toEqual(registro);
  await capturar(page, info, "09-aprovacao-concluida.png");
});

test("falhas de chat e nuvem não duplicam recursos", async ({ page, request }, info) => {
  await aplicarFalhas(page, "Falhas da Renata");
  await capturar(page, info, "10-falhas-configuradas.png");
  await enviar(page, "Renata Duarte", "concluido");
  verificar("renata.duarte@nimbus.dev", "pagamentos", "analista-de-produto", "junior");
  const consolidado = await estado(request, "renata.duarte@nimbus.dev");
  expect(consolidado.canais.every((c) => c.registros === 1)).toBe(true);
  expect(consolidado.papeis_nuvem.every((p) => p.atribuicoes === 1)).toBe(true);
  const registro = await obter(request, sistemas + "/admin/registro");
  expect(registro.filter((r) => r.efeito === "duplicado")).toEqual([]);
  expect(registro.filter((r) => r.sistema === "chat" && r.status === 503)).toHaveLength(3);
  expect(registro.filter((r) => r.sistema === "nuvem" && r.status === 504)).toHaveLength(1);
  await capturar(page, info, "11-admissao-com-falhas.png");
});

test("desligamentos completos, isolamento de terceiros e falhas de e-mail", async ({ page, request }, info) => {
  await aplicarFalhas(page, "Desativar falhas");
  await enviar(page, "Marcos Vieira", "concluido");
  verificar("marcos.vieira@nimbus.dev", null, null, null, ["--desligado"]);
  expect(await estado(request, "marcos.vieira@nimbus.dev")).toEqual(semAcessos);
  expect(await estado(request, "priscila.alencar@nimbus.dev")).toEqual(priscilaInicial);
  await capturar(page, info, "12-desligamento-marcos.png");
  await aplicarFalhas(page, "Falhas da Priscila");
  await enviar(page, "Priscila Alencar", "concluido");
  verificar("priscila.alencar@nimbus.dev", null, null, null, ["--desligado"]);
  expect(await estado(request, "priscila.alencar@nimbus.dev")).toEqual(semAcessos);
  const registro = await obter(request, sistemas + "/admin/registro");
  expect(registro.filter((r) => r.sistema === "email" && r.status === 503)).toHaveLength(2);
  await capturar(page, info, "13-desligamento-priscila.png");
});

test("trilha, estado consolidado e códigos de erro do contrato", async ({ page, request }, info) => {
  await consultar(page, tiago);
  const trilha = await obter(request, api + "/pedidos/" + tiago.pedido_id + "/trilha");
  expect(trilha.map((e) => e.etapa)).toContain("pedido_estruturado");
  expect(trilha.map((e) => e.etapa)).toContain("decisao_gestor");
  expect(trilha.map((e) => e.etapa)).toContain("chamada_sistema");
  const decisao = trilha.findIndex((e) => e.etapa === "decisao_gestor");
  for (const recurso of ["infraestrutura", "deploy-producao"]) {
    expect(trilha.findIndex((e) => e.etapa === "chamada_sistema" &&
      e.detalhe.recurso === recurso && ["PUT", "POST"].includes(e.detalhe.metodo))).toBeGreaterThan(decisao);
  }
  await expect(page.getByTestId("trilha-auditoria")).toBeVisible();
  await expect(page.getByTestId("trilha-auditoria")).toContainText("Decisão do gestor");
  await capturar(page, info, "14-trilha-auditoria.png");
  await page.goto("/#simuladores");
  await page.getByLabel("E-mail corporativo").fill("tiago.prado@nimbus.dev");
  await page.getByRole("button", { name: "Consultar acessos", exact: true }).click();
  await expect(page.getByTestId("estado-acessos")).toContainText("deploy-producao");
  await capturar(page, info, "15-acessos-consolidados.png");
  for (const url of ["/pedidos/ausente", "/pedidos/ausente/trilha"]) {
    expect((await request.get(api + url)).status()).toBe(404);
  }
  expect((await request.post(api + "/pedidos/ausente/respostas", {
    data: { pendencia_id: "ausente", resposta: { aprovado: false } },
  })).status()).toBe(404);
  expect((await request.post(api + "/pedidos", { data: { texto: " " } })).status()).toBe(422);
  expect((await obter(request, sistemas + "/admin/registro")).some((r) => r.efeito === "duplicado")).toBe(false);
});

test("interface móvel e estado de erro de consulta", async ({ page }, info) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await consultar(page, tiago);
  await expect(page.getByTestId("pedido-situacao")).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  await capturar(page, info, "16-pedido-mobile.png");
  await page.getByRole("button", { name: "Novo pedido", exact: true }).click();
  await page.getByLabel("Solicitação do RH").focus();
  await page.keyboard.press("Tab");
  expect(await page.evaluate(() => document.activeElement !== document.body)).toBe(true);
  await page.getByLabel("ID do pedido").fill("pedido-inexistente-qa");
  const retorno = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos/pedido-inexistente-qa",
  );
  await page.getByRole("button", { name: "Consultar pedido", exact: true }).click();
  expect((await retorno).status()).toBe(404);
  await expect(page.getByRole("alert").filter({ hasText: /não encontrado/i })).toBeVisible();
  await capturar(page, info, "17-erro-consulta-mobile.png");
  await page.context().setOffline(true);
  await page.getByLabel("ID do pedido").fill(tiago.pedido_id);
  await page.getByRole("button", { name: "Consultar pedido", exact: true }).click();
  await expect(page.getByRole("alert")).toBeVisible();
  await page.context().setOffline(false);
  await page.getByRole("button", { name: "Consultar pedido", exact: true }).click();
  await conferirTela(page, tiago);
});
