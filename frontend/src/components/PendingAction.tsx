import { useState } from "react";
import { Check, MessageSquareText, Send, ShieldCheck, X } from "lucide-react";
import { labels, type Pending, type Answer } from "../domain";
import { Button } from "./ui/Button";
import { Panel } from "./ui/Panel";
import { Field } from "./ui/Field";

type Props = { pending: Pending; busy: boolean; onAnswer: (answer: Answer) => void };

export function PendingAction({ pending, busy, onAnswer }: Props) {
  const [reply, setReply] = useState("");
  const approval = pending.tipo === "aprovacao";
  return <Panel className="pending">
    <h2>{approval ? <ShieldCheck aria-hidden /> : <MessageSquareText aria-hidden />}
      {approval ? "Decisão do gestor" : "Informação pendente"}</h2>
    <p>{pending.mensagem}</p>
    {approval ? <>
      <p className="hint">Responsável · {pending.gestor.nome} · {pending.gestor.email}</p>
      <ul className="resource-tags">{pending.acessos.map(item =>
        <li key={item.sistema + item.recurso}>{labels[item.sistema]} · {item.recurso}</li>)}</ul>
      <p className="hint">A recusa mantém os acessos comuns e encerra o pedido.</p>
      <div className="actions">
        <Button onClick={() => onAnswer({ aprovado: true })} disabled={busy}><Check aria-hidden />Aprovar acessos</Button>
        <Button variant="outline" onClick={() => onAnswer({ aprovado: false })} disabled={busy}><X aria-hidden />Recusar acessos</Button>
      </div>
    </> : <form className="inline-form" onSubmit={event => { event.preventDefault(); onAnswer({ texto: reply.trim() }); }}>
      <Field htmlFor="reply" label="Resposta do RH">
        <input id="reply" autoComplete="off" value={reply} onChange={e => setReply(e.target.value)}
          maxLength={8000} required disabled={busy} placeholder="Informe o dado solicitado" />
      </Field>
      <Button type="submit" disabled={busy || !reply.trim()}><Send aria-hidden />Enviar resposta</Button>
    </form>}
    <div className="identifier"><span>ID da pendência</span><code data-testid="pendencia-id">{pending.id}</code></div>
  </Panel>;
}
