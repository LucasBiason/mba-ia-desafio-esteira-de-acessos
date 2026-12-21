"""Projeções de leitura da própria sessão, sem manter um segundo histórico."""

from datetime import UTC, datetime

from google.adk import Event
from google.adk.plugins.base_plugin import BasePlugin
from google.adk.sessions import Session


def _item(evento: Event, etapa: str, detalhe: dict) -> dict:
    return {
        "horario": datetime.fromtimestamp(evento.timestamp, UTC).isoformat(),
        "etapa": etapa,
        "detalhe": detalhe,
    }


class Auditoria(BasePlugin):
    def __init__(self):
        super().__init__(name="auditoria")

    async def on_event_callback(self, *, invocation_context, event: Event):
        # O nó de validação oferece o pedido estruturado mesmo quando a saída
        # do agente chega como conteúdo de modelo, sem event.output.
        mudancas = event.actions.state_delta
        metadados = dict(event.custom_metadata or {})
        itens = list(metadados.pop("chamadas", []))
        if "pedido" in mudancas:
            itens.append(_item(event, "pedido_estruturado", mudancas["pedido"]))
        if itens:
            event.custom_metadata = {**metadados, "trilha": itens}
        return event


def historico(sessao: Session) -> tuple[dict | None, list[dict]]:
    pendencia = None
    trilha = []
    for evento in sessao.events:
        trilha.extend((evento.custom_metadata or {}).get("trilha", []))
        if falha := evento.actions.state_delta.get("falha"):
            trilha.append(_item(evento, "falha", falha))
        for chamada in evento.get_function_calls():
            if chamada.name != "adk_request_input" or not evento.long_running_tool_ids:
                continue
            dados = chamada.args or {}
            pendencia = {
                "id": chamada.id,
                "mensagem": dados["message"],
                **dados["payload"],
            }
            etapa = (
                "pergunta_rh"
                if pendencia["tipo"] == "dado_faltante"
                else "pedido_aprovacao"
            )
            trilha.append(_item(evento, etapa, pendencia))
        for resposta in evento.get_function_responses():
            if (
                not pendencia
                or resposta.id != pendencia["id"]
                or evento.author != "user"
            ):
                continue
            detalhe = {"pendencia_id": resposta.id, **(resposta.response or {})}
            if pendencia["tipo"] == "aprovacao":
                etapa = "decisao_gestor"
                detalhe["gestor"] = pendencia["gestor"]
            else:
                etapa = "resposta_rh"
            trilha.append(_item(evento, etapa, detalhe))
            pendencia = None
    return pendencia, sorted(trilha, key=lambda item: item["horario"])


def apresentar(sessao: Session) -> dict:
    pendencia, _ = historico(sessao)
    estado = sessao.state
    pedido = estado.get("pedido", {})
    acessos = {"criados": [], "revogados": []}
    destino = "revogados" if pedido.get("tipo") == "desligamento" else "criados"
    acessos[destino] = estado.get("confirmados", [])
    situacao = "aguardando_resposta" if pendencia else estado.get("situacao", "falhou")
    return {
        "pedido_id": sessao.id,
        "situacao": situacao,
        "pendencia": pendencia,
        "pedido": pedido,
        "acessos": acessos,
    }
