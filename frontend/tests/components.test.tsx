import { act, cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { AuditTrail } from "../src/components/AuditTrail";
import { Simulators } from "../src/components/Simulators";
import type { Order } from "../src/domain";

const order: Order = {
  pedido_id: "p-1", situacao: "concluido", pendencia: null,
  pedido: {}, acessos: { criados: [], revogados: [] },
};
const normal = { email: {modo: "nenhum"}, github: {modo: "nenhum"}, chat: {modo: "nenhum"}, nuvem: {modo: "nenhum"} };
const response = (data: unknown) => new Response(JSON.stringify(data));
const fetcher = vi.fn<typeof fetch>();

function deferred<T>() {
  let resolve!: (value: T) => void;
  let reject!: (reason: unknown) => void;
  const promise = new Promise<T>((yes, no) => { resolve = yes; reject = no; });
  return { promise, resolve, reject };
}

beforeEach(() => vi.stubGlobal("fetch", fetcher.mockReset()));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe("Trilha do pedido", () => {
  it("apresenta decisão, etapa genérica e falha HTTP sem mascarar o resultado", async () => {
    const when = "2026-12-21T12:00:00Z";
    fetcher.mockResolvedValueOnce(response([
      { horario: when, etapa: "pedido_estruturado", detalhe: {} },
      { horario: when, etapa: "decisao_gestor", detalhe: { id: "e1", aprovado: true } },
      { horario: when, etapa: "decisao_gestor", detalhe: { id: "e2", aprovado: false } },
      { horario: when, etapa: "chamada_sistema", detalhe: { sistema: "servico-desconhecido", metodo: "POST", recurso: "leitura", erro: "Timeout" } },
      { horario: when, etapa: "nova_etapa", detalhe: {} },
    ]));
    render(<AuditTrail order={order} />);
    expect(await screen.findByText("Pedido interpretado")).toBeTruthy();
    expect(screen.getByText("Decisão do gestor · Aprovado")).toBeTruthy();
    expect(screen.getByText("Decisão do gestor · Recusado")).toBeTruthy();
    expect(screen.getByText("Sistema · POST · leitura · Timeout")).toBeTruthy();
    expect(screen.getByText("nova_etapa")).toBeTruthy();
    expect(screen.getByText("5 eventos · Horário de Brasília")).toBeTruthy();
  });

  it("oferece atualização depois de erro de leitura da trilha", async () => {
    fetcher.mockRejectedValueOnce(new Error("offline")).mockResolvedValueOnce(response([]));
    render(<AuditTrail order={order} />);
    const user = userEvent.setup();
    expect((await screen.findByRole("alert")).textContent).toContain("Serviço indisponível");
    await user.click(screen.getByRole("button", {name: "Atualizar trilha"}));
    expect(await screen.findByText("0 eventos · Horário de Brasília")).toBeTruthy();
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it.each(["resolve", "reject"] as const)("ignora leitura obsoleta quando %s após mudança de pedido", async outcome => {
    const first = deferred<Response>();
    fetcher.mockReturnValueOnce(first.promise).mockResolvedValueOnce(response([]));
    const { rerender } = render(<AuditTrail order={order} />);
    expect(screen.getByText("Carregando eventos…")).toBeTruthy();
    const signal = fetcher.mock.calls[0][1]?.signal;
    rerender(<AuditTrail order={{ ...order, pedido_id: "p-2" }} />);
    expect(signal?.aborted).toBe(true);
    expect(await screen.findByText("0 eventos · Horário de Brasília")).toBeTruthy();
    await act(async () => {
      if (outcome === "resolve") first.resolve(response([{ horario: "2026-12-21T12:00:00Z", etapa: "evento-antigo", detalhe: {} }]));
      else first.reject(new Error("obsoleto"));
      await first.promise.catch(() => undefined);
    });
    expect(screen.queryByText("evento-antigo")).toBeNull();
    expect(screen.queryByRole("alert")).toBeNull();
    expect(screen.getByText("0 eventos · Horário de Brasília")).toBeTruthy();
  });
});

describe("Proteção contra alterações dos simuladores em processamento", () => {
  it("bloqueia atualização concorrente enquanto um pedido é processado", async () => {
    fetcher.mockResolvedValueOnce(response(normal));
    render(<Simulators processing />);
    const user = userEvent.setup();
    const current = await screen.findByTestId("falhas-ativas");
    expect(within(current).getAllByText("Sem falhas")).toHaveLength(4);
    expect(screen.getByText(/Há um pedido em processamento/)).toBeTruthy();
    expect((screen.getByRole("button", {name: "Restaurar simuladores"}) as HTMLButtonElement).disabled).toBe(true);
    await user.click(screen.getByRole("button", {name: "Atualizar falhas"}));
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it.each(["resolve", "reject"] as const)("cancela atualização inicial obsoleta quando %s após desmontagem", async outcome => {
    const first = deferred<Response>();
    fetcher.mockReturnValueOnce(first.promise).mockResolvedValueOnce(response(normal));
    const firstView = render(<Simulators processing={false} />);
    const signal = fetcher.mock.calls[0][1]?.signal;
    firstView.unmount();
    expect(signal?.aborted).toBe(true);
    render(<Simulators processing={false} />);
    await screen.findByTestId("falhas-ativas");
    await act(async () => {
      if (outcome === "resolve") first.resolve(response({ ...normal, chat: { modo: "lento", vezes: 2, ms: 2222 } }));
      else first.reject(new Error("obsoleto"));
      await first.promise.catch(() => undefined);
    });
    await waitFor(() => expect(screen.getByTestId("falhas-ativas").textContent).not.toContain("2222"));
    expect(screen.queryByRole("alert")).toBeNull();
  });
});
