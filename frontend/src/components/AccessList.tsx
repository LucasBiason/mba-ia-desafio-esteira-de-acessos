import { Cloud, GitFork, Mail, MessagesSquare } from "lucide-react";
import { labels, systems, type Resource } from "../domain";

const icons = { email: Mail, github: GitFork, chat: MessagesSquare, nuvem: Cloud };

export function AccessList({ resources, testId = "lista-acessos" }: { resources: Resource[]; testId?: string }) {
  return <ul className="systems" data-testid={testId}>{systems.map(system => {
    const Icon = icons[system];
    const entries = resources.filter(item => item.sistema === system);
    const total = entries.reduce((count, item) => count + (item.quantidade ?? 1), 0);
    return <li key={system}>
      <div className="system-title"><Icon size={18} aria-hidden /><strong>{labels[system]}</strong><span>{total}</span></div>
      {entries.length === 0 ? <span className="hint">Nenhum acesso</span> :
        <ul className="resource-tags">{entries.map(item =>
          <li key={item.recurso} className={(item.quantidade ?? 1) > 1 ? "duplicate" : ""}>
            {item.recurso === "conta" ? "Conta de e-mail" : item.recurso}
            {item.quantidade !== undefined && <span> × {item.quantidade}</span>}
          </li>)}</ul>}
    </li>;
  })}</ul>;
}
