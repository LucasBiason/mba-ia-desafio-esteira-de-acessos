import { useEffect, useState, useRef } from "react";
import { Header } from "./components/Header";
import { OrderDetail } from "./components/OrderDetail";
import { OrderForm } from "./components/OrderForm";
import { Simulators } from "./components/Simulators";
import { useOrder } from "./hooks/useOrder";

export function App() {
  const [admin, setAdmin] = useState(() => location.hash === "#simuladores");
  const controller = useOrder();
  const main = useRef<HTMLElement>(null);
  const { order } = controller;
  useEffect(() => {
    const change = () => setAdmin(location.hash === "#simuladores");
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [admin, order?.pedido_id, order?.pendencia?.id]);

  return <>
    <a className="skip" href="#conteudo" onClick={event => { event.preventDefault(); main.current?.focus(); }}>Pular para o conteúdo</a>
    <Header admin={admin} />
    <main ref={main} tabIndex={-1} className="container" id="conteudo">
      <div hidden={admin}>
        {order ? <OrderDetail controller={controller} order={order} /> : <OrderForm controller={controller} />}
      </div>
      {admin && <Simulators processing={!!controller.loading} />}
    </main>
  </>;
}
