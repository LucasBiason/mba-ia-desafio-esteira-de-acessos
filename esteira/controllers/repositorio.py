"""Operações de sessão necessárias ao controlador de pedidos."""

from typing import Protocol

from google.adk.sessions import Session


class Repositorio(Protocol):
    usuario: str

    async def abrir(self, texto: str) -> str: ...

    async def obter(self, pedido_id: str) -> Session: ...

    async def registrar_falha(self, pedido_id: str, detalhe: dict) -> None: ...
