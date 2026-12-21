"""Execução de uma sessão ADK por pedido do RH."""

import asyncio
from uuid import uuid4

from google.adk import Event, Runner, Workflow
from google.adk.apps.app import App
from google.adk.events import EventActions
from google.adk.sessions import Session
from google.adk.sessions.sqlite_session_service import SqliteSessionService
from google.genai import types

from .auditoria import Auditoria, apresentar, historico


class PedidoInexistente(Exception):
    pass


class PendenciaInvalida(Exception):
    pass


class RespostaIncompativel(Exception):
    pass


class Pedidos:
    def __init__(self, fluxo: Workflow, banco: str):
        self.sessoes = SqliteSessionService(db_path=banco)
        self.runner = Runner(
            app=App(name="esteira", root_agent=fluxo, plugins=[Auditoria()]),
            session_service=self.sessoes,
        )
        self.exclusao = asyncio.Lock()

    async def obter(self, pedido_id: str) -> Session:
        sessao = await self.sessoes.get_session(
            app_name="esteira", user_id="rh", session_id=pedido_id
        )
        if sessao is None:
            raise PedidoInexistente
        return sessao

    async def abrir(self, texto: str) -> dict:
        async with self.exclusao:
            pedido_id = str(uuid4())
            await self.sessoes.create_session(
                app_name="esteira",
                user_id="rh",
                session_id=pedido_id,
                state={"texto": texto},
            )
            return await self._executar(pedido_id, types.Part(text=texto))

    async def responder(
        self, pedido_id: str, pendencia_id: str, resposta: dict
    ) -> dict:
        async with self.exclusao:
            sessao = await self.obter(pedido_id)
            pendencia, _ = historico(sessao)
            if not pendencia or pendencia["id"] != pendencia_id:
                raise PendenciaInvalida
            campo = "aprovado" if pendencia["tipo"] == "aprovacao" else "texto"
            if campo not in resposta:
                raise RespostaIncompativel
            retorno = types.FunctionResponse(
                id=pendencia_id, name="adk_request_input", response=resposta
            )
            return await self._executar(
                pedido_id, types.Part(function_response=retorno)
            )

    async def _executar(self, pedido_id: str, parte: types.Part) -> dict:
        try:
            erro_fluxo = False
            async for evento in self.runner.run_async(
                user_id="rh",
                session_id=pedido_id,
                new_message=types.Content(role="user", parts=[parte]),
            ):
                if evento.error_code:
                    erro_fluxo = True
            if erro_fluxo:
                raise RuntimeError("Falha no fluxo do ADK.")
        except Exception as erro:
            # A API evita expor o texto da exceção de um provedor ou credenciais.
            sessao = await self.obter(pedido_id)
            detalhe: dict[str, str | int] = {"erro": type(erro).__name__}
            codigo = getattr(erro, "code", None)
            if isinstance(codigo, int):
                detalhe["codigo"] = codigo
            falha = Event(
                author="esteira",
                actions=EventActions(
                    state_delta={"situacao": "falhou", "falha": detalhe}
                ),
            )
            await self.sessoes.append_event(session=sessao, event=falha)
        return apresentar(await self.obter(pedido_id))
