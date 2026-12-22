import type { Account, Answer, Failures, Order, RecordEntry } from "./domain";

const admin = "/simuladores/admin";
const orders = "/api/pedidos";
const unavailable = "Serviço indisponível. Verifique a API e os simuladores locais.";

export function orderPath(id: string) {
  if (!/^[A-Za-z0-9_-]+$/.test(id)) throw new Error("Informe um ID de pedido válido.");
  return orders + "/" + id;
}

async function request<T>(path: string, data?: unknown, signal?: AbortSignal): Promise<T> {
  const write = data !== undefined;
  let response: Response;
  try {
    response = await fetch(path, {
      method: write ? "POST" : "GET",
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      signal,
      ...(write ? { headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) } : {}),
    });
  } catch {
    throw new Error(write ? "A conexão caiu. Confira o resultado antes de reenviar." : unavailable);
  }
  if (!response.ok) {
    if (response.status === 404 && path.startsWith(orders)) throw new Error("Pedido não encontrado. Confira o ID informado.");
    if (response.status === 409) throw new Error("Essa pendência já foi respondida ou mudou. Atualize o pedido.");
    if (response.status === 422) throw new Error("A API recusou os dados. Confira os campos e tente novamente.");
    throw new Error(write ? "Não foi possível confirmar a operação. Confira o resultado antes de reenviar." : unavailable);
  }
  try {
    return await response.json() as T;
  } catch {
    throw new Error("O serviço não devolveu uma resposta válida. Confira a configuração local.");
  }
}

export const api = {
  open: (texto: string) => request<Order>(orders, { texto }),
  get: (id: string) => request<Order>(orderPath(id)),
  answer: (id: string, pendencia_id: string, resposta: Answer) =>
    request<Order>(orderPath(id) + "/respostas", { pendencia_id, resposta }),
  trail: (id: string, signal: AbortSignal) =>
    request<RecordEntry[]>(orderPath(id) + "/trilha", undefined, signal),
  account: (email: string) => request<Account>(admin + "/estado?" + new URLSearchParams({ email })),
  failures: (signal?: AbortSignal) => request<Failures>(admin + "/falhas", undefined, signal),
  configure: (config: Partial<Failures>) => request<Failures>(admin + "/falhas", config),
  reset: () => request<{ situacao: string }>(admin + "/reset", {}),
};

export const message = (error: unknown) => error instanceof Error ? error.message : unavailable;
