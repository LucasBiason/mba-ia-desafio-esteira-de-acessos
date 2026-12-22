"""Adapta o serviço de sessões SQLite do ADK ao ciclo de um pedido."""

from uuid import uuid4

from google.adk import Event
from google.adk.events import EventActions
from google.adk.sessions import Session
from google.adk.sessions.sqlite_session_service import SqliteSessionService

from esteira.errors.pedido_inexistente import PedidoInexistente


class RepositorioPedidos:
    """O Runner e o repositório compartilham a mesma sessão e o mesmo histórico."""

    def __init__(self, banco: str, aplicacao: str, usuario: str) -> None:
        self.sessoes = SqliteSessionService(db_path=banco)
        self.aplicacao = aplicacao
        self.usuario = usuario

    async def abrir(self, texto: str) -> str:
        pedido_id = str(uuid4())
        await self.sessoes.create_session(
            app_name=self.aplicacao,
            user_id=self.usuario,
            session_id=pedido_id,
            state={"texto": texto},
        )
        return pedido_id

    async def obter(self, pedido_id: str) -> Session:
        sessao = await self.sessoes.get_session(
            app_name=self.aplicacao,
            user_id=self.usuario,
            session_id=pedido_id,
        )
        if sessao is None:
            raise PedidoInexistente
        return sessao

    async def registrar_falha(self, pedido_id: str, detalhe: dict) -> None:
        sessao = await self.obter(pedido_id)
        falha = Event(
            author=self.aplicacao,
            actions=EventActions(state_delta={"situacao": "falhou", "falha": detalhe}),
        )
        await self.sessoes.append_event(session=sessao, event=falha)
