"""Campos que o leitor pode extrair. Nenhum autoriza uma operação."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class Pedido(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    tipo: Literal["admissao", "desligamento"] | None = None
    pessoa: str | None = None
    time: str | None = None
    cargo: str | None = None
    nivel: str | None = None
