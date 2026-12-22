import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, message } from "../src/api";

const fetcher = vi.fn<typeof fetch>();
const document = (body: unknown, status: number) => new Response(JSON.stringify(body), { status });

beforeEach(() => vi.stubGlobal("fetch", fetcher.mockReset()));
afterEach(() => vi.unstubAllGlobals());

describe("Fronteira HTTP do painel", () => {
  it.each([
    [409, "Essa pendência já foi respondida ou mudou. Atualize o pedido."],
    [422, "A API recusou os dados. Confira os campos e tente novamente."],
    [503, "Serviço indisponível. Verifique a API e os simuladores locais."],
  ])("traduz a leitura HTTP %i sem expor dados internos", async (status, expected) => {
    fetcher.mockResolvedValueOnce(document({ detalhe: "interno" }, status));
    await expect(api.get("pedido-1")).rejects.toThrow(expected);
  });

  it("não recomenda reenvio automático diante de falha de escrita", async () => {
    fetcher.mockResolvedValueOnce(document({}, 504));
    await expect(api.open("Pedido")).rejects.toThrow("Não foi possível confirmar a operação. Confira o resultado antes de reenviar.");
    expect(fetcher).toHaveBeenCalledTimes(1);
  });

  it("distingue indisponibilidade de leitura e escrita após falha de conexão", async () => {
    fetcher.mockRejectedValue(new TypeError("offline"));
    await expect(api.get("pedido-1")).rejects.toThrow("Serviço indisponível");
    await expect(api.open("Pedido")).rejects.toThrow("A conexão caiu. Confira o resultado antes de reenviar.");
    expect(fetcher).toHaveBeenCalledTimes(2);
  });

  it("não interpreta uma resposta que não seja JSON como pedido", async () => {
    fetcher.mockResolvedValueOnce(new Response("<html>indisponível</html>"));
    await expect(api.get("pedido-1")).rejects.toThrow("O serviço não devolveu uma resposta válida.");
  });

  it("distingue 404 dos simuladores de um pedido inexistente", async () => {
    fetcher.mockResolvedValueOnce(document({}, 404));
    await expect(api.account("exemplo@nimbus.dev")).rejects.toThrow("Serviço indisponível");
  });

  it("omite credenciais e encaminha cancelamento sem repetir uma leitura", async () => {
    const { signal } = new AbortController();
    fetcher.mockResolvedValueOnce(document([], 200));
    await expect(api.trail("pedido-1", signal)).resolves.toEqual([]);
    expect(fetcher).toHaveBeenCalledWith("/api/pedidos/pedido-1/trilha", {
      method: "GET", cache: "no-store", credentials: "omit", redirect: "error", signal,
    });
  });

  it("usa mensagem neutra para exceções de tipo desconhecido", () => {
    expect(message(new Error("Mensagem pública"))).toBe("Mensagem pública");
    expect(message({ segredo: "interno" })).toBe("Serviço indisponível. Verifique a API e os simuladores locais.");
  });
});
