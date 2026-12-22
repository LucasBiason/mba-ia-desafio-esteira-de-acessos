"""Coordene o pedido e suas retomadas até a próxima pausa ou o fim."""

import asyncio

from google.adk import Runner
from google.genai import types

from esteira.controllers.repositorio import Repositorio
from esteira.observability.auditoria import historico
from esteira.serializers.pedido import apresentar
from esteira.validators.pendencia import validar


class Pedidos:
    """Serializa as escritas desde a conferência da pendência até a nova pausa."""

    def __init__(self, runner: Runner, repositorio: Repositorio) -> None:
        self.runner = runner
        self.repositorio = repositorio
        self.exclusao = asyncio.Lock()

    async def consultar(self, pedido_id: str) -> dict:
        sessao = await self.repositorio.obter(pedido_id)
        pendencia, _ = historico(sessao)
        return apresentar(sessao.id, sessao.state, pendencia)

    async def trilha(self, pedido_id: str) -> list[dict]:
        sessao = await self.repositorio.obter(pedido_id)
        _, trilha = historico(sessao)
        return trilha

    async def abrir(self, texto: str) -> dict:
        async with self.exclusao:
            pedido_id = await self.repositorio.abrir(texto)
            return await self._executar(pedido_id, types.Part(text=texto))

    async def responder(
        self, pedido_id: str, pendencia_id: str, resposta: dict
    ) -> dict:
        async with self.exclusao:
            sessao = await self.repositorio.obter(pedido_id)
            pendencia, _ = historico(sessao)
            validar(pendencia, pendencia_id, resposta)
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
                user_id=self.repositorio.usuario,
                session_id=pedido_id,
                new_message=types.Content(role="user", parts=[parte]),
            ):
                if evento.error_code:
                    erro_fluxo = True
            if erro_fluxo:
                raise RuntimeError("Falha no fluxo do ADK.")
        except Exception as erro:  # noqa: BLE001 — Fronteira de erros do Runner ADK.
            # Não persista o texto de exceções de provedores ou credenciais.
            detalhe: dict[str, str | int] = {"erro": type(erro).__name__}
            codigo = getattr(erro, "code", None)
            if isinstance(codigo, int):
                detalhe["codigo"] = codigo
            await self.repositorio.registrar_falha(pedido_id, detalhe)
        return await self.consultar(pedido_id)
