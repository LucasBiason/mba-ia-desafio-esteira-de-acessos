"""Transporte MCP somente leitura para conferir um pedido no diretório."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from esteira.models.pedido import Pedido
from esteira.validators.diretorio import Conferencia, Consulta, validar


@asynccontextmanager
async def _conectar(url: str) -> AsyncGenerator[Consulta]:
    async with (
        asyncio.timeout(15),
        streamable_http_client(url) as (leitura, escrita, _),
        ClientSession(leitura, escrita) as sessao,
    ):
        await sessao.initialize()

        async def consultar(ferramenta: str, **argumentos: str) -> dict:
            resultado = await sessao.call_tool(ferramenta, argumentos)
            if resultado.isError or not isinstance(resultado.structuredContent, dict):
                raise RuntimeError("Diretório sem resultado estruturado.")
            return resultado.structuredContent

        yield consultar


async def conferir(pedido: Pedido, texto: str, url: str) -> Conferencia:
    """Forneça uma sessão MCP que só abre se a validação exigir consulta."""
    return await validar(pedido, texto, _conectar(url))
