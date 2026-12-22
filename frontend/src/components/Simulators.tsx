import { useEffect, useRef, useState } from "react";
import { FlaskConical, RefreshCw, RotateCcw, TriangleAlert } from "lucide-react";
import { api, message } from "../api";
import { labels, modes, systems, type Failures, type Failure, type System } from "../domain";
import { AccountSearch } from "./AccountSearch";
import { Alert } from "./ui/Alert";
import { Button } from "./ui/Button";
import { Field } from "./ui/Field";
import { Panel } from "./ui/Panel";

const normal: Failures = {
  email: { modo: "nenhum" }, github: { modo: "nenhum" },
  chat: { modo: "nenhum" }, nuvem: { modo: "nenhum" },
};
const presets: Record<string, Failures> = {
  "Falhas da Renata": { ...normal, chat: { modo: "indisponivel", vezes: 3 }, nuvem: { modo: "grava_e_falha", vezes: 1 } },
  "Falhas da Priscila": { ...normal, email: { modo: "indisponivel", vezes: 2 } },
  "Desativar falhas": normal,
};

export function Simulators({ processing }: { processing: boolean }) {
  const [config, setConfig] = useState<Failures>();
  const [system, setSystem] = useState<System>("chat");
  const [mode, setMode] = useState<Failure["modo"]>("indisponivel");
  const [times, setTimes] = useState("1");
  const [ms, setMs] = useState("1000");
  const [feedback, setFeedback] = useState<{ message: string; success: boolean }>();
  const [busy, setBusy] = useState(true);
  const [resetCount, setResetCount] = useState(0);
  const dialog = useRef<HTMLDialogElement>(null);
  const disabled = busy || processing;
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void api.failures(signal).then(
      result => { if (!signal.aborted) setConfig(result); },
      error => { if (!signal.aborted) setFeedback({ message: message(error), success: false }); },
    ).finally(() => { if (!signal.aborted) setBusy(false); });
    return () => controller.abort();
  }, []);

  async function apply(change?: Partial<Failures>, reset = false) {
    if (disabled) return;
    setBusy(true);
    setFeedback(undefined);
    try {
      if (reset) {
        await api.reset();
        setResetCount(count => count + 1);
        setConfig(undefined);
        setFeedback({ message: "Simuladores restaurados. O histórico de pedidos permanece na API.", success: true });
      }
      setConfig(change ? await api.configure(change) : await api.failures());
      if (!reset) setFeedback({ message: change ? "Configuração aplicada." : "Configuração atualizada.", success: true });
    } catch (error) {
      setFeedback({ message: message(error), success: false });
    } finally {
      setBusy(false);
    }
  }

  function configure() {
    const failure: Failure = { modo: mode };
    if (mode !== "nenhum") failure.vezes = Number(times);
    if (mode === "lento") failure.ms = Number(ms);
    void apply({ [system]: failure });
  }

  return <>
    <div className="page-intro"><span className="eyebrow">Ambiente de teste</span><h1>Simuladores</h1>
      <p>Consulte os acessos e controle as falhas nos serviços fictícios da Nimbus.</p></div>
    {processing && <p role="status" className="notice">Há um pedido em processamento. Aguarde para alterar os simuladores.</p>}
    <div className="workspace qa-grid">
      <div className="stack">
        <AccountSearch key={resetCount} />
        <Panel className="reset">
          <h2><RotateCcw aria-hidden />Restaurar ambiente</h2>
          <p className="hint">A restauração refaz os acessos iniciais e apaga as falhas e o registro dos simuladores. Os pedidos da API permanecem.</p>
          <Button variant="destructive" disabled={disabled} onClick={() => dialog.current?.showModal()}>Restaurar simuladores</Button>
          <dialog ref={dialog} aria-labelledby="confirm-title" aria-describedby="confirm-note">
            <h2 id="confirm-title"><TriangleAlert aria-hidden />Restaurar simuladores?</h2>
            <p id="confirm-note">Os acessos de teste serão substituídos pelos dados iniciais. O registro e as falhas serão apagados. Conclua ou abandone os pedidos pendentes antes de restaurar. Após a restauração, crie um novo pedido.</p>
            <div className="actions">
              <Button variant="outline" onClick={() => dialog.current?.close()}>Cancelar</Button>
              <Button variant="destructive" disabled={disabled} onClick={() => { dialog.current?.close(); void apply(undefined, true); }}>Confirmar restauração</Button>
            </div>
          </dialog>
        </Panel>
      </div>
      <Panel className="faults">
        <div className="section-heading">
          <h2><FlaskConical aria-hidden />Injeção de falhas</h2>
          <Button variant="ghost" aria-label="Atualizar falhas" disabled={busy} className="small" onClick={() => void apply()}><RefreshCw aria-hidden /></Button>
        </div>
        <p className="hint">Cada cenário substitui as falhas nos quatro sistemas até o número de escritas indicado.</p>
        <div className="actions">{Object.entries(presets).map(([name, value]) =>
          <Button variant="outline" disabled={disabled} key={name} onClick={() => void apply(value)}>{name}</Button>)}</div>
        {busy && <p role="status">Atualizando configuração…</p>}
        {feedback && <Alert {...feedback} />}
        {config && <dl className="fault-list" data-testid="falhas-ativas">{systems.map(id => {
          const fault = config[id];
          return <div key={id}><dt>{labels[id]}</dt><dd>{modes[fault.modo]}{fault.vezes ? ` × ${fault.vezes}` : ""}{fault.ms !== undefined ? ` · ${fault.ms} ms` : ""}</dd></div>;
        })}</dl>}
        <details className="advanced">
          <summary>Configurar um sistema</summary>
          <form className="stack" onSubmit={event => { event.preventDefault(); configure(); }}>
            <Field htmlFor="system" label="Sistema">
              <select id="system" value={system} onChange={e => setSystem(e.target.value as System)}>{systems.map(id => <option key={id} value={id}>{labels[id]}</option>)}</select>
            </Field>
            <Field htmlFor="mode" label="Modo de falha">
              <select id="mode" value={mode} onChange={e => setMode(e.target.value as Failure["modo"])}>{Object.entries(modes).map(([id, label]) => <option key={id} value={id}>{label}</option>)}</select>
            </Field>
            {mode !== "nenhum" && <Field htmlFor="times" label="Número de escritas">
              <input type="number" required min="1" max="20" id="times" value={times} onChange={e => setTimes(e.target.value)} />
            </Field>}
            {mode === "lento" && <Field htmlFor="milliseconds" label="Atraso em milissegundos">
              <input type="number" required id="milliseconds" min="0" max="15000" value={ms} onChange={e => setMs(e.target.value)} />
            </Field>}
            <Button type="submit" disabled={disabled}>Aplicar falha</Button>
          </form>
        </details>
      </Panel>
    </div>
  </>;
}
