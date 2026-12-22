import { useState } from "react";
import { Search } from "lucide-react";
import { api, message } from "../api";
import { accountResources, type Account } from "../domain";
import { Alert } from "./ui/Alert";
import { Field } from "./ui/Field";
import { Button } from "./ui/Button";
import { Panel } from "./ui/Panel";
import { AccessList } from "./AccessList";

export function AccountSearch() {
  const [email, setEmail] = useState("");
  const [state, setState] = useState<{ email: string; account: Account } | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function search() {
    const address = email.trim().toLowerCase();
    setBusy(true);
    setError("");
    setState(null);
    try {
      setState({ email: address, account: await api.account(address) });
    } catch (error) {
      setError(message(error));
    } finally {
      setBusy(false);
    }
  }
  return <Panel>
    <h2><Search aria-hidden />Estado dos acessos</h2>
    <p className="hint">Confira os recursos atuais e a contagem por canal ou papel.</p>
    <form className="inline-form" onSubmit={event => { event.preventDefault(); void search(); }}>
      <Field label="E-mail corporativo" htmlFor="email">
        <input id="email" type="email" autoComplete="off" required value={email} maxLength={254} disabled={busy}
          pattern="[^@\s]+@[Nn][Ii][Mm][Bb][Uu][Ss]\.[Dd][Ee][Vv]" title="Use um endereço fictício @nimbus.dev"
          placeholder="marcos.vieira@nimbus.dev" onChange={event => setEmail(event.target.value)} />
      </Field>
      <Button type="submit" disabled={busy || !email.trim()}>{busy ? "Consultando…" : "Consultar acessos"}</Button>
    </form>
    {error && <Alert message={error} />}
    {state && <div data-testid="estado-acessos" className="account-result">
      <p role="status"><strong>{state.email}</strong></p>
      <AccessList resources={accountResources(state.account)} testId="recursos-atuais" />
    </div>}
  </Panel>;
}
