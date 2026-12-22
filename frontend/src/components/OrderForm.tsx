import { useState } from "react";
import { ArrowRight, Check, ChevronRight, CirclePlus, FileText, ListChecks, LoaderCircle, Search, Trash2 } from "lucide-react";
import { scenarios, statusLabels } from "../domain";
import type { OrderController } from "../hooks/useOrder";
import { Button } from "./ui/Button";
import { Field } from "./ui/Field";
import { Panel } from "./ui/Panel";
import { Alert } from "./ui/Alert";
import { NetworkArt } from "./NetworkArt";

export function OrderForm({ controller }: { controller: OrderController }) {
  const [text, setText] = useState(scenarios[0].text);
  const [id, setId] = useState("");
  const selected = scenarios.find(item => text === item.text);
  const { loading, error, recent, submit, find } = controller;
  const busy = !!loading;

  return <>
    <div className="hero">
      <div>
        <span className="eyebrow">Gestão de identidades</span>
        <h1>Esteira de acessos</h1>
        <p>Gerencie admissões e desligamentos nos quatro sistemas da Nimbus.</p>
      </div>
      <NetworkArt />
    </div>
    <div className="workspace" aria-busy={busy}>
      <div className="stack">
        <Panel>
          <div className="section-heading">
            <h2><CirclePlus aria-hidden />Novo pedido</h2>
            <Button variant="ghost" className="small" disabled={busy || !text} onClick={() => setText("")}><Trash2 aria-hidden />Limpar</Button>
          </div>
          <form onSubmit={event => { event.preventDefault(); void submit(text); }}>
            <Field htmlFor="request" label="Solicitação do RH">
              <textarea id="request" rows={4} maxLength={8000} required value={text} disabled={busy}
                onChange={event => setText(event.target.value)} aria-describedby="request-hint"
                placeholder="Informe o nome, o time, o cargo e o nível da pessoa ou descreva o desligamento." />
            </Field>
            <p id="request-hint" className="hint">Use apenas dados fictícios. O texto será interpretado pelo Gemini.</p>
            {selected?.fault && <p className="notice">Para reproduzir este cenário, ative as falhas em <a href="#simuladores">Simuladores</a> antes de enviar.</p>}
            <div className="submit-row">
              <span className="counter">{text.length.toLocaleString("pt-BR")} / 8.000</span>
              <Button type="submit" disabled={busy || !text.trim()}>
                {loading === "Processando pedido…" ? <><LoaderCircle className="spin" aria-hidden />Processando pedido…</> : <>Enviar pedido<ArrowRight aria-hidden /></>}
              </Button>
            </div>
          </form>
          {busy && <p className="hint feedback" role="status">{loading} Aguarde sem reenviar.</p>}
        </Panel>
        {error && <Alert message={error} />}
        <Panel>
          <h2><Search aria-hidden />Consultar por ID</h2>
          <form className="inline-form" onSubmit={event => { event.preventDefault(); void find(id); }}>
            <Field label="ID do pedido" htmlFor="order-id">
              <input id="order-id" required maxLength={128} autoComplete="off" placeholder="Cole o identificador do pedido" value={id} disabled={busy} onChange={e => setId(e.target.value)} />
            </Field>
            <Button variant="outline" type="submit" disabled={busy || !id.trim()}>Consultar pedido</Button>
          </form>
          {!!recent.length && <div className="recent"><h3>Recentes nesta sessão</h3>{recent.map(item =>
            <button key={item.pedido_id} disabled={busy} onClick={() => void find(item.pedido_id)}>
              <span>{item.pedido.pessoa || item.pedido_id}</span><span>{statusLabels[item.situacao]}<ChevronRight aria-hidden size={16} /></span>
            </button>)}</div>}
        </Panel>
      </div>
      <Panel className="scenarios">
        <h2><ListChecks aria-hidden />Cenários de teste</h2>
        <p className="hint">Escolha um exemplo para preencher o pedido.</p>
        <div className="scenario-list">{scenarios.map(item => {
          const active = item === selected;
          return <button key={item.name} disabled={busy} onClick={() => setText(item.text)} aria-pressed={active} aria-label={item.name}>
            <span className="avatar" aria-hidden>{item.name.split(" ").map(word => word[0]).join("")}</span>
            <span className="scenario-copy"><strong>{item.name}</strong><span>{item.title}</span></span>
            {active ? <Check size={18} aria-hidden /> : <FileText size={16} aria-hidden />}
          </button>;
        })}</div>
      </Panel>
    </div>
  </>;
}
