import { useState } from "react";
import { ArrowLeft, CircleCheckBig, Clock3, Copy, ListChecks, RefreshCw, TriangleAlert } from "lucide-react";
import { describe, statusLabels, type Order } from "../domain";
import type { OrderController } from "../hooks/useOrder";
import { AccessList } from "./AccessList";
import { AuditTrail } from "./AuditTrail";
import { PendingAction } from "./PendingAction";
import { Alert } from "./ui/Alert";
import { Button } from "./ui/Button";
import { Panel } from "./ui/Panel";

const icons = { aguardando_resposta: Clock3, concluido: CircleCheckBig, falhou: TriangleAlert };

export function OrderDetail({ controller, order }: { controller: OrderController; order: Order }) {
  const [copied, setCopied] = useState("");
  const { error, loading, answer, clear, find } = controller;
  const { pedido, pedido_id, situacao, pendencia, acessos } = order;
  const off = pedido.tipo === "desligamento";
  const entries = off ? acessos.revogados : acessos.criados;
  const Icon = icons[situacao];
  async function copy() {
    try {
      await navigator.clipboard.writeText(pedido_id);
      setCopied("ID copiado.");
    } catch {
      setCopied("Selecione o ID para copiar manualmente.");
    }
  }

  return <>
    <div className="toolbar">
      <Button variant="ghost" disabled={!!loading} onClick={clear}><ArrowLeft aria-hidden />Novo pedido</Button>
      <Button variant="outline" disabled={!!loading} onClick={() => void find(pedido_id)}><RefreshCw aria-hidden />Atualizar pedido</Button>
    </div>
    <div className="workspace details-grid">
      <div className="stack">
        <Panel className="summary">
          <div className="section-heading">
            <span className="eyebrow">{off ? "Desligamento" : pedido.tipo ? "Admissão" : "Pedido do RH"}</span>
            <span className={`badge ${situacao}`} data-testid="pedido-situacao" data-situacao={situacao} role="status">
              <Icon size={16} aria-hidden />{statusLabels[situacao]}
            </span>
          </div>
          <h1>{pedido.pessoa || "Identificação pendente"}</h1>
          {!off && <dl className="profile">{Object.entries({ Time: pedido.time, Cargo: pedido.cargo, Nível: pedido.nivel }).map(([label, value]) =>
            <div key={label}><dt>{label}</dt><dd>{describe(value)}</dd></div>)}</dl>}
          <div className="identifier">
            <span>ID do pedido</span><code data-testid="pedido-id">{pedido_id}</code>
            <Button variant="ghost" className="small" onClick={copy}><Copy aria-hidden />Copiar ID</Button>
          </div>
          {copied && <span className="hint" role="status">{copied}</span>}
        </Panel>
        {loading && <p role="status">{loading}</p>}
        {error && <Alert message={error} />}
        {situacao === "falhou" && <Alert message="O pedido falhou. Confira as alterações confirmadas e a trilha antes de tentar novamente." />}
        {pendencia && <PendingAction key={pendencia.id} pending={pendencia} busy={!!loading} onAnswer={answer} />}
        <Panel>
          <h2><ListChecks aria-hidden />{off ? "Acessos revogados" : "Acessos concedidos"} <span className="count">{entries.length}</span></h2>
          <AccessList resources={entries} />
        </Panel>
      </div>
      <AuditTrail order={order} key={[pedido_id, pendencia?.id, situacao].join(":")} />
    </div>
  </>;
}
