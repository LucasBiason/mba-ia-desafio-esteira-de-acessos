import { Cloud, FlaskConical, Layers3, Monitor } from "lucide-react";

export function Header({ admin }: { admin: boolean }) {
  return <header className="site-header">
    <div className="container header-inner">
      <a href="#pedidos" className="brand" aria-label="Nimbus, pedidos">
        <span><Cloud size={24} strokeWidth={2.6} aria-hidden /></span>Nimbus
      </a>
      <nav aria-label="Navegação principal">
        <a href="#pedidos" aria-current={!admin ? "page" : undefined}><Layers3 size={17} aria-hidden />Pedidos</a>
        <a href="#simuladores" aria-current={admin ? "page" : undefined}><FlaskConical size={17} aria-hidden />Simuladores</a>
      </nav>
      <span className="local"><Monitor size={16} aria-hidden />Ambiente local</span>
    </div>
  </header>;
}
