"""Grafo ADK. O agente lê, os nós de código validam e aplicam a política."""

from collections.abc import Awaitable, Callable
from dataclasses import asdict

from google.adk import Agent, Context, Event, Workflow
from google.adk.events import EventActions, RequestInput
from google.adk.workflow import START, JoinNode, node

from esteira.models.acesso import SISTEMAS, Acesso, Sistema
from esteira.models.pedido import Pedido
from esteira.policies.acesso import abrangencia, admissao
from esteira.validators.diretorio import PERGUNTAS, Conferencia, respaldado


def _corrigir(ctx: Context, extraido: Pedido) -> Pedido:
    """Uma resposta curta não pode sobrescrever o restante do pedido."""
    atual = dict(ctx.state["pedido"])
    campo = ctx.state["campo"]
    for nome, valor in extraido.model_dump().items():
        if nome != campo and atual.get(nome):
            continue
        if nome == "tipo" or respaldado(valor, ctx.state["resposta_rh"]):
            atual[nome] = valor
        elif nome == campo:
            atual[nome] = None
    return Pedido.model_validate(atual)


def criar_fluxo(
    agente: Agent,
    politica: dict,
    conferir: Callable[[Pedido, str], Awaitable[Conferencia]],
    atender: Callable[
        [Sistema, str, list[Acesso], bool], Awaitable[tuple[dict, list[dict]]]
    ],
) -> Workflow:
    async def validar(ctx: Context, node_input: Pedido):
        pedido = _corrigir(ctx, node_input) if ctx.state.get("campo") else node_input
        resultado = await conferir(pedido, ctx.state["texto"])
        ctx.state["pedido"] = resultado.pedido.model_dump()
        ctx.state["campo"] = resultado.campo
        if resultado.campo:
            return Event(
                actions=EventActions(route="perguntar"), output=resultado.campo
            )
        ctx.state["email"] = resultado.email
        ctx.state["gestor"] = resultado.gestor
        return Event(
            actions=EventActions(route=pedido.tipo),
            output=resultado.pedido.model_dump(),
        )

    def perguntar(node_input: str):
        return RequestInput(
            message=PERGUNTAS[node_input],
            payload={"tipo": "dado_faltante", "campo": node_input},
        )

    def complementar(ctx: Context, node_input: dict):
        resposta = node_input["texto"]
        ctx.state["resposta_rh"] = resposta
        ctx.state["texto"] = f"{ctx.state['texto']}\n{resposta}"
        return {"campo": ctx.state["campo"], "resposta": resposta}

    def admitir(ctx: Context, node_input: dict):
        comuns, sensiveis = admissao(politica, node_input["time"], node_input["nivel"])
        ctx.state["sensiveis"] = [asdict(a) for a in sensiveis]
        return [asdict(a) for a in comuns]

    def desligar():
        return [asdict(a) for a in abrangencia(politica)]

    def criar_ramo(sistema: Sistema):
        @node(name=f"atender_{sistema}")
        async def executar(ctx: Context, node_input: list[Acesso]):
            resultado, chamadas = await atender(
                sistema,
                ctx.state["email"],
                node_input,
                ctx.state["pedido"]["tipo"] == "desligamento",
            )
            return Event(output=resultado, custom_metadata={"chamadas": chamadas})

        return executar

    def consolidar(ctx: Context, node_input: dict):
        anteriores = ctx.state.get("confirmados", [])
        novos = [a for ramo in node_input.values() for a in ramo["acessos"]]
        ctx.state["confirmados"] = anteriores + novos
        falhas = {k: r["falha"] for k, r in node_input.items() if r["falha"]}
        if falhas:
            ctx.state["falha"] = falhas
            return Event(actions=EventActions(route="fim"), output=falhas)
        if ctx.state.get("sensiveis"):
            return Event(
                actions=EventActions(route="gestor"), output=ctx.state["sensiveis"]
            )
        return Event(actions=EventActions(route="fim"), output="Lote confirmado")

    def solicitar_aprovacao(ctx: Context, node_input: list):
        gestor = ctx.state["gestor"]
        return RequestInput(
            message=f"{gestor['nome']} aprova os acessos sensíveis de {ctx.state['pedido']['pessoa']}?",
            payload={"tipo": "aprovacao", "gestor": gestor, "acessos": node_input},
        )

    def decidir(ctx: Context, node_input: dict):
        pendentes = ctx.state["sensiveis"]
        ctx.state["sensiveis"] = []
        if node_input["aprovado"] is True:
            return Event(actions=EventActions(route="conceder"), output=pendentes)
        return Event(
            actions=EventActions(route="fim"), output="Acessos sensíveis recusados"
        )

    def finalizar(ctx: Context):
        ctx.state["situacao"] = "falhou" if ctx.state.get("falha") else "concluido"
        return ctx.state["situacao"]

    ramos = tuple(criar_ramo(sistema) for sistema in SISTEMAS)
    juntar = JoinNode(name="juntar")
    return Workflow(
        name="esteira",
        edges=[
            (START, agente, validar),
            (
                validar,
                {"perguntar": perguntar, "admissao": admitir, "desligamento": desligar},
            ),
            (perguntar, complementar, agente),
            (admitir, ramos),
            (desligar, ramos),
            (ramos, juntar, consolidar),
            (consolidar, {"gestor": solicitar_aprovacao, "fim": finalizar}),
            (solicitar_aprovacao, decidir),
            (decidir, {"conceder": ramos, "fim": finalizar}),
        ],
    )
