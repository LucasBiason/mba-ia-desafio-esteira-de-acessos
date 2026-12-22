import { useRef, useState } from "react";
import { api, message } from "../api";
import type { Answer, Order } from "../domain";

export function useOrder() {
  const [order, setOrder] = useState<Order | null>(null);
  const [recent, setRecent] = useState<Order[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState("");
  const lock = useRef(false);

  async function run(action: string, request: () => Promise<Order>) {
    if (lock.current) return;
    lock.current = true;
    setLoading(action);
    setError("");
    try {
      const result = await request();
      setOrder(result);
      setRecent(previous => [result, ...previous.filter(item => item.pedido_id !== result.pedido_id)].slice(0, 8));
    } catch (error) {
      setError(message(error));
    } finally {
      lock.current = false;
      setLoading("");
    }
  }

  function answer(value: Answer) {
    const pending = order?.pendencia;
    if (order && pending) void run("Enviando resposta…", () => api.answer(order.pedido_id, pending.id, value));
  }

  return {
    order, recent, error, loading, answer,
    submit: (text: string) => run("Processando pedido…", () => api.open(text.trim())),
    find: (id: string) => run("Consultando pedido…", () => api.get(id.trim())),
    clear() {
      if (lock.current) return;
      setError("");
      setOrder(null);
    },
  };
}

export type OrderController = ReturnType<typeof useOrder>;
