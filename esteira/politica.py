"""Regras de acesso. Este módulo não conhece o modelo nem os serviços."""

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

type Sistema = Literal["email", "github", "chat", "nuvem"]
SISTEMAS: tuple[Sistema, ...] = ("email", "github", "chat", "nuvem")


@dataclass(frozen=True, order=True)
class Acesso:
    sistema: Sistema
    recurso: str


def normalizar(texto: str) -> str:
    letras = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in letras if not unicodedata.combining(c)).strip()


def email_corporativo(nome: str) -> str:
    partes = normalizar(nome).split()
    if len(partes) < 2:
        raise ValueError("Informe nome e sobrenome.")
    primeiro, ultimo = (re.sub("[^a-z]", "", p) for p in (partes[0], partes[-1]))
    if not primeiro or not ultimo:
        raise ValueError("Nome inválido para e-mail corporativo.")
    return f"{primeiro}.{ultimo}@nimbus.dev"


def _recursos(bloco: dict) -> set[Acesso]:
    recursos = {Acesso("email", "conta")} if bloco.get("email") else set()
    recursos.update(Acesso("github", t) for t in bloco.get("times_github", []))
    recursos.update(Acesso("chat", c) for c in bloco.get("canais", []))
    recursos.update(Acesso("nuvem", p) for p in bloco.get("papeis_nuvem", []))
    return recursos


def admissao(
    politica: dict, time: str, nivel: str
) -> tuple[list[Acesso], list[Acesso]]:
    """Devolve dois lotes disjuntos, primeiro os comuns e depois os reservados."""
    perfil = (
        _recursos(politica["todos"])
        | _recursos(politica["por_time"][time])
        | _recursos(politica["por_nivel"][nivel])
    )
    sensiveis = _recursos(politica["sensiveis"])
    return sorted(perfil - sensiveis), sorted(perfil & sensiveis)


def abrangencia(politica: dict) -> list[Acesso]:
    """Na saída, examinar também times e canais fora do perfil de admissão."""
    blocos = (
        politica["todos"],
        *politica["por_time"].values(),
        *politica["por_nivel"].values(),
        politica["sensiveis"],
    )
    return sorted(
        {a for b in blocos for a in _recursos(b) if a.sistema in {"github", "chat"}}
    )
