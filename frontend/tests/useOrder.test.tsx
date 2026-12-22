import { act, cleanup, renderHook } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useOrder } from "../src/hooks/useOrder";
import type { Order } from "../src/domain";

const order = (id: string): Order => ({
  pedido_id: id, situacao: "concluido", pendencia: null,
  pedido: { tipo: "admissao", pessoa: "Pessoa fictícia" }, acessos: { criados: [], revogados: [] },
});
const fetcher = vi.fn<typeof fetch>();
const response = (result: Order) => new Response(JSON.stringify(result));

beforeEach(() => vi.stubGlobal("fetch", fetcher.mockReset()));
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

describe("Controlador de pedidos", () => {
  it("não abre dois pedidos em paralelo e preserva operação enquanto carregando", async () => {
    const { result } = renderHook(() => useOrder());
    let resolve!: (value: Response) => void;
    fetcher.mockImplementationOnce(() => new Promise<Response>(settle => { resolve = settle; }));
    let pending!: Promise<void>;
    act(() => { pending = result.current.submit("  Novo pedido  "); });
    expect(result.current.loading).toBe("Processando pedido…");
    act(() => { result.current.clear(); void result.current.submit("Duplicado"); });
    expect(fetcher).toHaveBeenCalledTimes(1);
    expect(fetcher.mock.calls[0][1]?.body).toBe(JSON.stringify({ texto: "Novo pedido" }));
    await act(async () => { resolve(response(order("a"))); await pending; });
    expect(result.current.order?.pedido_id).toBe("a");
    act(() => result.current.answer({ aprovado: true }));
    expect(fetcher).toHaveBeenCalledTimes(1);
    act(() => result.current.clear());
    expect(result.current.order).toBeNull();
    expect(result.current.recent.map(item => item.pedido_id)).toEqual(["a"]);
    act(() => result.current.answer({ aprovado: false }));
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it("mantém até oito históricos únicos, priorizando o pedido consultado", async () => {
    const { result } = renderHook(() => useOrder());
    for (let i = 1; i <= 9; i++) {
      fetcher.mockResolvedValueOnce(response(order(`p-${i}`)));
      await act(() => result.current.find(` p-${i} `));
    }
    expect(result.current.recent.map(item => item.pedido_id)).toEqual(["p-9", "p-8", "p-7", "p-6", "p-5", "p-4", "p-3", "p-2"]);
    fetcher.mockResolvedValueOnce(response(order("p-5")));
    await act(() => result.current.find("p-5"));
    expect(result.current.recent.map(item => item.pedido_id)).toEqual(["p-5", "p-9", "p-8", "p-7", "p-6", "p-4", "p-3", "p-2"]);
  });
});
