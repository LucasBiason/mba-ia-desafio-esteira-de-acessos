"""Valide o texto do RH e confronte o perfil com as consultas do diretório."""

import re
from collections.abc import Awaitable, Callable
from contextlib import AbstractAsyncContextManager
from dataclasses import dataclass

from esteira.models.pedido import Pedido
from esteira.policies.acesso import email_corporativo, normalizar

type Consulta = Callable[..., Awaitable[dict]]

PERGUNTAS = {
    "tipo": "O pedido é de admissão ou desligamento?",
    "pessoa": "Qual é o nome completo da pessoa?",
    "time": "Qual é o time da pessoa?",
    "cargo": "Qual é o cargo da pessoa?",
    "nivel": "Qual é o nível da pessoa?",
}


@dataclass(frozen=True)
class Conferencia:
    pedido: Pedido
    campo: str | None = None
    email: str | None = None
    gestor: dict | None = None


def _termos(texto: str) -> str:
    texto = re.sub(r"[^a-z0-9]+", " ", normalizar(texto)).strip()
    variantes = {
        "engenheira": "engenheiro",
        "plena": "pleno",
        "jr": "junior",
        "sr": "senior",
    }
    return " ".join(variantes.get(t, t) for t in texto.split())


def respaldado(valor: str | None, texto: str) -> bool:
    """Recusa, por exemplo, um time que o modelo deduziu sem menção no texto."""
    termo = _termos(valor or "")
    return bool(termo) and f" {termo} " in f" {_termos(texto)} "


async def validar(
    pedido: Pedido, texto: str, diretorio: AbstractAsyncContextManager[Consulta]
) -> Conferencia:
    if not pedido.tipo:
        return Conferencia(pedido, campo="tipo")
    if not pedido.pessoa or not respaldado(pedido.pessoa, texto):
        return Conferencia(pedido, campo="pessoa")

    async with diretorio as consultar:
        if pedido.tipo == "desligamento":
            cadastro = await consultar(
                "consultar_colaborador", nome_ou_email=pedido.pessoa
            )
            if not cadastro["encontrado"] or cadastro.get("situacao") != "ativo":
                return Conferencia(pedido, campo="pessoa")
            confirmado = pedido.model_copy(
                update={
                    "pessoa": cadastro["nome"],
                    "time": None,
                    "cargo": None,
                    "nivel": None,
                }
            )
            return Conferencia(confirmado, email=cadastro["email"])

        try:
            email = email_corporativo(pedido.pessoa)
        except ValueError:
            return Conferencia(pedido, campo="pessoa")
        if not pedido.time or not respaldado(pedido.time, texto):
            return Conferencia(pedido, campo="time")
        time = await consultar("consultar_time", nome_ou_id=pedido.time)
        if not time["encontrado"]:
            return Conferencia(pedido, campo="time")

        perfil = await consultar("listar_cargos")
        cargos = {_termos(c["nome"]): c["id"] for c in perfil["cargos"]}
        niveis = {_termos(n): n for n in perfil["niveis"]}
        cargo = cargos.get(_termos(pedido.cargo or ""))
        nivel = niveis.get(_termos(pedido.nivel or ""))
        if not cargo or not respaldado(pedido.cargo, texto):
            return Conferencia(pedido, campo="cargo")
        if not nivel or not respaldado(pedido.nivel, texto):
            return Conferencia(pedido, campo="nivel")
        confirmado = pedido.model_copy(
            update={"time": time["id"], "cargo": cargo, "nivel": nivel}
        )
        return Conferencia(confirmado, email=email, gestor=time["gestor"])
