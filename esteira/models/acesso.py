"""Identidade de um acesso no conjunto autorizado para uma pessoa."""

from dataclasses import dataclass
from typing import Literal

type Sistema = Literal["email", "github", "chat", "nuvem"]
SISTEMAS: tuple[Sistema, ...] = ("email", "github", "chat", "nuvem")


@dataclass(frozen=True, order=True)
class Acesso:
    sistema: Sistema
    recurso: str
