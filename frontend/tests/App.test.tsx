import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { App } from "../src/App";
import { scenarios, type Order, type Pending } from "../src/domain";

const fetcher = vi.fn<typeof fetch>();
const response = (data: unknown, status = 200) => new Response(JSON.stringify(data), { status });
const base: Order = {
  pedido_id: "pedido-1",
  situacao: "concluido",
  pendencia: null,
  pedido: { tipo: "admissao", pessoa: "Tiago Prado", time: "plataforma", nivel: "senior", cargo: "engenheiro-de-software" },
  acessos: { criados: [{ sistema: "chat", recurso: "geral" }], revogados: [] },
};
const pending = (pendencia: Pending): Order => ({ ...base, situacao: "aguardando_resposta", pendencia });
const approval = pending({
  tipo: "aprovacao", gestor: { nome: "Sofia Arantes", email: "sofia.arantes@nimbus.dev" },
  id: "aprovacao-2", mensagem: "Aprovar o acesso?", acessos: [{ sistema: "github", recurso: "infraestrutura" }],
});
const trail = [{ horario: "2026-12-21T12:00:00Z", etapa: "chamada_sistema", detalhe: { sistema: "chat", metodo: "POST", recurso: "geral", status: 201 } }];
const normal = { email: {modo: "nenhum"}, github: {modo: "nenhum"}, chat: {modo: "nenhum"}, nuvem: {modo: "nenhum"} };

beforeEach(() => {
  window.history.replaceState(null, "", "/#pedidos");
  vi.stubGlobal("scrollTo", vi.fn());
  vi.stubGlobal("fetch", fetcher.mockReset());
  HTMLDialogElement.prototype.showModal = function () { this.open = true; };
  HTMLDialogElement.prototype.close = function () { this.open = false; };
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function setup(order: Order) {
  fetcher.mockImplementation(async path => {
    if (String(path).endsWith("/trilha")) return response(trail);
    if (String(path).endsWith("/respostas")) return response(base);
    return response(order);
  });
  render(<App />);
  return userEvent.setup();
}

const button = (name: string) => screen.getByRole("button", { name });
const sent = (url: string) => {
  const call = fetcher.mock.calls.find(([path, init]) => path === url && init?.method === "POST");
  return call ? JSON.parse(String(call[1]?.body)) : null;
};

describe("Pedidos", () => {
  it("preenche sem enviar, transmite apenas o texto e exibe o histórico em Brasília", async () => {
    const user = setup(base);
    await user.click(button("Tiago Prado"));
    expect(fetcher).not.toHaveBeenCalled();
    await user.click(button("Enviar pedido"));
    expect(sent("/api/pedidos")).toEqual({ texto: scenarios[3].text });
    expect((await screen.findByTestId("pedido-situacao")).textContent).toBe("Concluído");
    expect(screen.getByTestId("pedido-id").textContent).toBe(base.pedido_id);
    const audit = within(screen.getByTestId("trilha-auditoria"));
    expect(await audit.findByText(/Chat · POST · geral · 201/)).toBeTruthy();
    expect(audit.getByText(/09:00:00/)).toBeTruthy();
    expect(screen.getByTestId("lista-acessos").textContent).toContain("geral");
  });

  it("responde ao RH com o identificador da pendência atual", async () => {
    const user = setup(pending({ tipo: "dado_faltante", campo: "time", id: "rh-1", mensagem: "Qual é o time?" }));
    await user.click(button("Enviar pedido"));
    await user.type(await screen.findByLabelText("Resposta do RH"), "Dados");
    await user.click(button("Enviar resposta"));
    expect(sent("/api/pedidos/pedido-1/respostas")).toEqual({ pendencia_id: "rh-1", resposta: { texto: "Dados" } });
    expect(await screen.findByText("Concluído")).toBeTruthy();
  });

  it.each([true, false])("retoma pelo ID e envia a decisão booleana %s", async approved => {
    const user = setup(approval);
    await user.type(screen.getByLabelText("ID do pedido"), "pedido-1");
    await user.click(button("Consultar pedido"));
    expect((await screen.findByTestId("pendencia-id")).textContent).toBe("aprovacao-2");
    expect(screen.getByText(/Sofia Arantes/)).toBeTruthy();
    expect(screen.getByText(/infraestrutura/)).toBeTruthy();
    await user.click(button(approved ? "Aprovar acessos" : "Recusar acessos"));
    expect(sent("/api/pedidos/pedido-1/respostas")).toEqual({ pendencia_id: "aprovacao-2", resposta: { aprovado: approved } });
    expect(await screen.findByText("Concluído")).toBeTruthy();
    expect(screen.queryByTestId("pendencia-id")).toBeNull();
  });

  it("rejeita a resposta já consumida e oferece atualização", async () => {
    const user = setup(approval);
    await user.click(button("Enviar pedido"));
    await screen.findByText(/Aprovar o acesso/);
    fetcher.mockResolvedValueOnce(response({}, 409));
    await user.click(button("Aprovar acessos"));
    expect((await screen.findByRole("alert")).textContent).toMatch(/Atualize o pedido/);
    expect(button("Atualizar pedido")).toBeTruthy();
  });

  it("não exibe o corpo interno de um erro da API", async () => {
    const user = setup(base);
    fetcher.mockResolvedValueOnce(response({ detail: "valor-interno" }, 404));
    await user.type(screen.getByLabelText("ID do pedido"), "pedido-xyz");
    await user.click(button("Consultar pedido"));
    expect((await screen.findByRole("alert")).textContent).toMatch(/Pedido não encontrado/);
    expect(screen.queryByText(/valor-interno/)).toBeNull();
  });

  it("mostra as revogações e não confunde falha com conclusão", async () => {
    const user = setup({ ...base, pedido: { tipo: "desligamento", pessoa: "Marcos Vieira" }, situacao: "falhou",
      acessos: { criados: [], revogados: [{ sistema: "github", recurso: "pagamentos" }] } });
    await user.click(button("Enviar pedido"));
    expect(await screen.findByText("Falhou")).toBeTruthy();
    expect(screen.getByRole("heading", { name: /Acessos revogados/ })).toBeTruthy();
    expect(screen.getByTestId("lista-acessos").textContent).toContain("pagamentos");
  });
});

describe("Simuladores", () => {
  beforeEach(() => {
    window.history.replaceState(null, "", "/#simuladores");
    fetcher.mockImplementation(async path => String(path).includes("/estado?")
      ? response({ email: true, times_github: [], canais: [{ canal: "geral", registros: 2 }], papeis_nuvem: [] })
      : response(normal));
    render(<App />);
  });

  it("consulta o e-mail codificado e preserva as contagens", async () => {
    const user = userEvent.setup();
    await user.type(screen.getByLabelText("E-mail corporativo"), "maria.silva@nimbus.dev");
    await user.click(button("Consultar acessos"));
    expect((await screen.findByTestId("estado-acessos")).textContent).toContain("geral × 2");
    expect(fetcher.mock.calls.map(([path]) => path)).toContain("/simuladores/admin/estado?email=maria.silva%40nimbus.dev");
  });

  it("aciona as duas falhas da Renata com a contagem do enunciado", async () => {
    const user = userEvent.setup();
    await screen.findByTestId("falhas-ativas");
    await user.click(button("Falhas da Renata"));
    expect(sent("/simuladores/admin/falhas")).toMatchObject({ chat: {modo: "indisponivel", vezes: 3}, nuvem: {modo: "grava_e_falha", vezes: 1} });
  });

  it("restaura somente após confirmação e permite cancelar", async () => {
    const user = userEvent.setup();
    await screen.findByTestId("falhas-ativas");
    await user.click(button("Restaurar simuladores"));
    expect(screen.getByRole("dialog").textContent).toContain("Conclua ou abandone os pedidos pendentes antes de restaurar. Após a restauração, crie um novo pedido.");
    await user.click(button("Cancelar"));
    expect(sent("/simuladores/admin/reset")).toBeNull();
    await user.click(button("Restaurar simuladores"));
    await user.click(button("Confirmar restauração"));
    await waitFor(() => expect(sent("/simuladores/admin/reset")).toEqual({}));
    expect(await screen.findByText(/Simuladores restaurados/)).toBeTruthy();
  });
});

describe("Navegação e apresentação de pedidos", () => {
  it("move o foco para o conteúdo e navega entre as telas pelo hash", async () => {
    const user = setup(base);
    await user.click(screen.getByRole("link", {name: "Pular para o conteúdo"}));
    expect(document.activeElement).toBe(screen.getByRole("main"));
    fetcher.mockImplementation(async () => response(normal));
    await user.click(screen.getByRole("link", {name: "Simuladores"}));
    expect(await screen.findByRole("heading", {name: "Simuladores"})).toBeTruthy();
    await screen.findByTestId("falhas-ativas");
    await user.click(screen.getByRole("link", {name: "Pedidos"}));
    expect(await screen.findByRole("heading", {name: "Esteira de acessos"})).toBeTruthy();
  });

  it("permite limpar e editar texto, sinaliza cenário com falhas e bloqueia envio vazio", async () => {
    const user = setup(base);
    const text = screen.getByLabelText("Solicitação do RH");
    await user.click(button("Limpar"));
    expect((text as HTMLTextAreaElement).value).toBe("");
    expect((button("Enviar pedido") as HTMLButtonElement).disabled).toBe(true);
    await user.click(button("Renata Duarte"));
    expect(screen.getByText(/Para reproduzir este cenário/)).toBeTruthy();
    await user.clear(text);
    await user.type(text, "  Pedido personalizado  ");
    expect(screen.queryByText(/Para reproduzir este cenário/)).toBeNull();
    await user.click(button("Enviar pedido"));
    expect(sent("/api/pedidos")).toEqual({ texto: "Pedido personalizado" });
  });

  it("mostra progresso sem reenviar e recupera pedido recente por ID", async () => {
    const unknown: Order = { ...base, pedido: {}, acessos: { criados: [], revogados: [] } };
    const user = setup(unknown);
    let finish!: (res: Response) => void;
    fetcher.mockImplementationOnce(() => new Promise<Response>(resolve => { finish = resolve; }));
    await user.click(button("Enviar pedido"));
    expect(screen.getByText(/Aguarde sem reenviar/)).toBeTruthy();
    expect((button("Processando pedido…") as HTMLButtonElement).disabled).toBe(true);
    finish(response(unknown));
    expect(await screen.findByRole("heading", {name: "Identificação pendente"})).toBeTruthy();
    expect(screen.getByText("Pedido do RH")).toBeTruthy();
    await user.click(button("Novo pedido"));
    expect(screen.getByRole("heading", {name: "Recentes nesta sessão"})).toBeTruthy();
    await user.click(screen.getByRole("button", {name: /pedido-1 Concluído/}));
    expect(await screen.findByTestId("pedido-id")).toBeTruthy();
    await user.click(button("Atualizar pedido"));
    expect(fetcher.mock.calls.filter(([path]) => path === "/api/pedidos/pedido-1")).toHaveLength(2);
  });

  it("copia o ID do pedido ou orienta cópia manual quando a permissão é negada", async () => {
    const user = setup(base);
    const clipboard = vi.spyOn(navigator.clipboard, "writeText");
    clipboard.mockResolvedValueOnce(undefined).mockRejectedValueOnce(new Error("Permissão negada"));
    await user.click(button("Enviar pedido"));
    await screen.findByTestId("pedido-id");
    await user.click(button("Copiar ID"));
    expect(await screen.findByText("ID copiado.")).toBeTruthy();
    expect(clipboard).toHaveBeenCalledWith("pedido-1");
    await user.click(button("Copiar ID"));
    expect(await screen.findByText("Selecione o ID para copiar manualmente.")).toBeTruthy();
  });
});

describe("Ajustes manuais e falhas de simuladores", () => {
  beforeEach(() => {
    window.history.replaceState(null, "", "/#simuladores");
  });

  it("permite configurar demora, remover falha e atualizar o estado exibido", async () => {
    fetcher.mockImplementation(async (path, init) => {
      if (String(path).endsWith("/falhas") && init?.method === "POST") {
        return response({ ...normal, ...JSON.parse(String(init.body)) });
      }
      return response(normal);
    });
    render(<App />);
    const user = userEvent.setup();
    await screen.findByTestId("falhas-ativas");
    await user.click(screen.getByText("Configurar um sistema"));
    await user.selectOptions(screen.getByLabelText("Sistema"), "nuvem");
    await user.selectOptions(screen.getByLabelText("Modo de falha"), "lento");
    await user.clear(screen.getByLabelText("Número de escritas"));
    await user.type(screen.getByLabelText("Número de escritas"), "2");
    await user.clear(screen.getByLabelText("Atraso em milissegundos"));
    await user.type(screen.getByLabelText("Atraso em milissegundos"), "3000");
    await user.click(button("Aplicar falha"));
    expect(sent("/simuladores/admin/falhas")).toEqual({ nuvem: {modo: "lento", vezes: 2, ms: 3000} });
    expect(await screen.findByText("Resposta lenta × 2 · 3000 ms")).toBeTruthy();
    await user.selectOptions(screen.getByLabelText("Modo de falha"), "nenhum");
    expect(screen.queryByLabelText("Número de escritas")).toBeNull();
    expect(screen.queryByLabelText("Atraso em milissegundos")).toBeNull();
    await user.click(button("Aplicar falha"));
    expect(fetcher.mock.calls.filter(([path, init]) => path === "/simuladores/admin/falhas" && init?.method === "POST").at(-1)?.[1]?.body).toBe(JSON.stringify({nuvem:{modo:"nenhum"}}));
    await screen.findByText("Configuração aplicada.");
    await user.click(button("Atualizar falhas"));
    expect(await screen.findByText("Configuração atualizada.")).toBeTruthy();
  });

  it("permite recuperar falha de leitura, mas informa falha de escrita sem repetir", async () => {
    fetcher.mockRejectedValueOnce(new Error("offline")).mockResolvedValue(response(normal));
    render(<App />);
    const user = userEvent.setup();
    expect((await screen.findByRole("alert")).textContent).toContain("Serviço indisponível");
    await user.click(button("Atualizar falhas"));
    expect(await screen.findByTestId("falhas-ativas")).toBeTruthy();
    fetcher.mockResolvedValueOnce(response({}, 503));
    await user.click(button("Falhas da Renata"));
    expect((await screen.findByRole("alert")).textContent).toContain("Confira o resultado antes de reenviar");
    expect(fetcher.mock.calls.filter(([path, init]) => path === "/simuladores/admin/falhas" && init?.method === "POST")).toHaveLength(1);
  });

  it("exibe erro da consulta de acessos, sem deixar resultado anterior visível", async () => {
    fetcher.mockImplementation(async path => String(path).includes("/estado?")
      ? response({ email: false, times_github: [], canais: [], papeis_nuvem: [] }) : response(normal));
    render(<App />);
    const user = userEvent.setup();
    await screen.findByTestId("falhas-ativas");
    await user.type(screen.getByLabelText("E-mail corporativo"), "MARIA.SILVA@nimbus.dev");
    await user.click(button("Consultar acessos"));
    expect((await screen.findByTestId("estado-acessos")).textContent).toContain("maria.silva@nimbus.dev");
    fetcher.mockResolvedValueOnce(response({}, 503));
    await user.click(button("Consultar acessos"));
    expect((await screen.findByRole("alert")).textContent).toContain("Serviço indisponível");
    expect(screen.queryByTestId("estado-acessos")).toBeNull();
  });
});

describe("Consistência do painel depois da restauração", () => {
  beforeEach(() => {
    window.history.replaceState(null, "", "/#simuladores");
  });

  it("limpa a consulta anterior, atualiza falhas e permite restauração repetida", async () => {
    const account = { email: true, times_github: [], canais: [], papeis_nuvem: [] };
    let restored = false;
    fetcher.mockImplementation(async path => {
      const url = String(path);
      if (url.includes("/estado?")) return response(account);
      if (url.endsWith("/reset")) {
        restored = true;
        return response({ situacao: "restaurado" });
      }
      return response(restored ? normal : { ...normal, chat: {modo: "indisponivel", vezes: 1} });
    });
    render(<App />);
    const user = userEvent.setup();
    expect(await screen.findByText("Indisponível (503) × 1")).toBeTruthy();
    await user.type(screen.getByLabelText("E-mail corporativo"), "maria.silva@nimbus.dev");
    await user.click(button("Consultar acessos"));
    expect(await screen.findByTestId("estado-acessos")).toBeTruthy();
    for (let i = 1; i <= 2; i++) {
      await user.click(button("Restaurar simuladores"));
      await user.click(button("Confirmar restauração"));
      expect(await screen.findByText(/Simuladores restaurados/)).toBeTruthy();
      await waitFor(() => expect((button("Restaurar simuladores") as HTMLButtonElement).disabled).toBe(false));
      expect(screen.queryByTestId("estado-acessos")).toBeNull();
      expect(screen.queryByText("Indisponível (503) × 1")).toBeNull();
      expect(fetcher.mock.calls.filter(([path]) => String(path).endsWith("/reset"))).toHaveLength(i);
    }
  });
});

it("permite restaurar após uma falha de configuração e não preserva erro obsoleto", async () => {
  window.history.replaceState(null, "", "/#simuladores");
  fetcher.mockResolvedValueOnce(response(normal)).mockResolvedValueOnce(response({}, 503))
    .mockResolvedValueOnce(response({ situacao: "restaurado" })).mockResolvedValueOnce(response(normal));
  render(<App />);
  const user = userEvent.setup();
  await screen.findByTestId("falhas-ativas");
  await user.click(button("Falhas da Priscila"));
  expect(await screen.findByRole("alert")).toBeTruthy();
  await user.click(button("Restaurar simuladores"));
  await user.click(button("Confirmar restauração"));
  expect(await screen.findByText(/Simuladores restaurados/)).toBeTruthy();
  await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
  expect((await screen.findByTestId("falhas-ativas")).textContent).not.toContain("Indisponível");
});
