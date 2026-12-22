import { useEffect, useState } from "react";
import { History, RefreshCw } from "lucide-react";
import { api, message } from "../api";
import { labels, type Order, type RecordEntry, type System } from "../domain";
import { Alert } from "./ui/Alert";
import { Button } from "./ui/Button";
import { Panel } from "./ui/Panel";

const stages: Record<string, string> = {
  pedido_estruturado: "Pedido interpretado", chamada_sistema: "Chamada ao sistema",
  pergunta_rh: "Pergunta ao RH", pedido_aprovacao: "Aprovação solicitada",
  resposta_rh: "Resposta do RH", decisao_gestor: "Decisão do gestor", falha: "Falha",
};
const clock = new Intl.DateTimeFormat("pt-BR", {
  dateStyle: "short", timeStyle: "medium", timeZone: "America/Sao_Paulo",
});

function summary({ etapa, detalhe }: RecordEntry) {
  if (etapa === "chamada_sistema") {
    const system = labels[detalhe.sistema as System] ?? "Sistema";
    return [system, detalhe.metodo, detalhe.recurso, detalhe.status ?? detalhe.erro].join(" · ");
  }
  if (etapa === "decisao_gestor") return detalhe.aprovado ? "Decisão do gestor · Aprovado" : "Decisão do gestor · Recusado";
  return stages[etapa] ?? etapa;
}

export function AuditTrail({ order }: { order: Order }) {
  const [log, setLog] = useState<{ items?: RecordEntry[]; error?: string }>({});
  const [reload, setReload] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void api.trail(order.pedido_id, signal).then(
      items => { if (!signal.aborted) setLog({ items }); },
      error => { if (!signal.aborted) setLog({ error: message(error) }); },
    );
    return () => controller.abort();
  }, [order, reload]);

  return <Panel className="audit" data-testid="trilha-auditoria">
    <div className="section-heading">
      <h2><History aria-hidden />Trilha de auditoria</h2>
      <Button variant="ghost" className="small" aria-label="Atualizar trilha" disabled={!log.items && !log.error}
        onClick={() => { setLog({}); setReload(n => n + 1); }}><RefreshCw aria-hidden /></Button>
    </div>
    <p className="hint">{log.items ? `${log.items.length} eventos · Horário de Brasília` : "Horário de Brasília"}</p>
    {log.error ? <Alert message={log.error} /> : !log.items ? <p role="status">Carregando eventos…</p> :
      <ol className="timeline">{log.items.map(item =>
        <li key={[item.horario, item.etapa, item.detalhe.caminho, item.detalhe.id].join(":")}>
          <details>
            <summary><time dateTime={item.horario}>{clock.format(new Date(item.horario))}</time><strong>{summary(item)}</strong></summary>
            <pre>{JSON.stringify(item.detalhe, null, 2)}</pre>
          </details>
        </li>,
      )}</ol>}
  </Panel>;
}
