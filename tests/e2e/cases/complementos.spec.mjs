import { expect, test } from "@playwright/test";

const frontend = process.env.NIMBUS_QA_FRONTEND ?? "http://127.0.0.1:18086";
const api = process.env.NIMBUS_QA_API ?? "http://127.0.0.1:8000";
const sistemas = process.env.NIMBUS_QA_SISTEMAS ?? "http://127.0.0.1:8100";
const exemplos = ["Carla Mendes", "Rodrigo Salles", "Beatriz Nunes", "Tiago Prado",
  "Renata Duarte", "Marcos Vieira", "Priscila Alencar"];
const semAcessos = { email: false, times_github: [], canais: [], papeis_nuvem: [] };

async function estado(request, email) {
  const resposta = await request.get(sistemas + "/admin/estado?email=" + encodeURIComponent(email));
  expect(resposta.status()).toBe(200);
  return resposta.json();
}

async function tabular(page, esperados) {
  const restantes = new Set(esperados);
  for (let i = 0; i < 45 && restantes.size; i++) {
    await page.keyboard.press("Tab");
    const foco = await page.evaluate(() => {
      const el = document.activeElement;
      return el?.id || el?.getAttribute("aria-label") || el?.textContent?.trim() || "";
    });
    restantes.delete(foco);
  }
  expect([...restantes], "Todos os controles devem ser alcançáveis por Tab").toEqual([]);
}

async function consultar(page, ordem) {
  await page.goto("/#pedidos");
  const novo = page.getByRole("button", { name: "Novo pedido", exact: true });
  if (await novo.isVisible()) await novo.click();
  await page.getByLabel("ID do pedido").fill(ordem.pedido_id);
  const retorno = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos/" + ordem.pedido_id &&
    r.request().method() === "GET",
  );
  await page.getByRole("button", { name: "Consultar pedido", exact: true }).click();
  expect(await (await retorno).json()).toEqual(ordem);
  await expect(page.getByTestId("pendencia-id")).toContainText(ordem.pendencia.id);
}

test("seleção de exemplos, teclado e restauração preservam o contrato", async ({ page, request }, info) => {
  expect(process.env.NIMBUS_QA_ISOLADO).toBe("1");
  for (const alvo of [frontend, api, sistemas]) {
    expect(["localhost", "127.0.0.1", "127.0.0.2"]).toContain(new URL(alvo).hostname);
  }
  expect((await request.post(sistemas + "/admin/reset", { data: {} })).ok()).toBe(true);
  let criacoes = 0;
  let restauracoes = 0;
  page.on("request", (r) => {
    const caminho = new URL(r.url()).pathname;
    if (r.method() === "POST" && caminho === "/api/pedidos") criacoes++;
    if (r.method() === "POST" && caminho === "/simuladores/admin/reset") restauracoes++;
  });

  for (const largura of [1440, 390]) {
    await page.setViewportSize({ width: largura, height: 844 });
    await page.goto("/#pedidos");
    await page.reload();
    await expect(page.getByLabel("Solicitação do RH")).toBeVisible();
    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Pular para o conteúdo" })).toBeFocused();
    await page.keyboard.press("Enter");
    await tabular(page, ["request", "Enviar pedido", "order-id"]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.screenshot({ path: info.outputPath("teclado-formulario-" + largura + ".png") });
  }
  for (const nome of exemplos) {
    await page.getByRole("button", { name: nome, exact: true }).click();
    await expect(page.getByLabel("Solicitação do RH")).toHaveValue(new RegExp(nome));
  }
  expect(criacoes).toBe(0);
  await page.getByLabel("Solicitação do RH").fill(
    "Admissão da Daniela Torres, engenheira de software sênior no time de Plataforma.",
  );
  const retorno = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/api/pedidos" && r.request().method() === "POST",
    { timeout: 180_000 },
  );
  await page.getByRole("button", { name: "Enviar pedido", exact: true }).click();
  const res = await retorno;
  expect(res.status()).toBe(201);
  const ordem = await res.json();
  expect(ordem.situacao).toBe("aguardando_resposta");
  expect(ordem.pendencia.tipo).toBe("aprovacao");
  expect(criacoes).toBe(1);
  const email = "daniela.torres@nimbus.dev";
  const antes = await estado(request, email);
  expect(antes.email).toBe(true);

  for (const largura of [1440, 390]) {
    await page.setViewportSize({ width: largura, height: 844 });
    await consultar(page, ordem);
    await page.getByRole("button", { name: "Novo pedido", exact: true }).focus();
    await tabular(page, ["Aprovar acessos", "Recusar acessos"]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
    await page.screenshot({ path: info.outputPath("teclado-decisao-" + largura + ".png") });
  }

  await page.goto("/#simuladores");
  await page.getByRole("button", { name: "Restaurar simuladores", exact: true }).click();
  await page.getByRole("button", { name: "Cancelar", exact: true }).click();
  expect(restauracoes).toBe(0);
  expect(await estado(request, email)).toEqual(antes);
  await page.getByRole("button", { name: "Restaurar simuladores", exact: true }).click();
  const reset = page.waitForResponse((r) =>
    new URL(r.url()).pathname === "/simuladores/admin/reset" && r.request().method() === "POST",
  );
  await page.getByRole("button", { name: "Confirmar restauração", exact: true }).click();
  expect((await reset).status()).toBe(200);
  expect(restauracoes).toBe(1);
  expect(await estado(request, email)).toEqual(semAcessos);
  const marcos = await estado(request, "marcos.vieira@nimbus.dev");
  expect(marcos.email).toBe(true);
  expect(marcos.times_github).toContain("pagamentos");
  await consultar(page, ordem);
  await page.screenshot({ path: info.outputPath("sessao-preservada-apos-restauracao.png") });
});
