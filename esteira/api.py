"""Ponto de entrada HTTP e composição dos componentes locais."""

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google.adk.models import BaseLlm
from pydantic import BaseModel, ConfigDict, Field, StrictBool

from .auditoria import apresentar, historico
from .fluxo import criar_fluxo
from .pedidos import Pedidos, PedidoInexistente, PendenciaInvalida, RespostaIncompativel


class Texto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    texto: str = Field(min_length=1, max_length=8000)


class Decisao(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aprovado: StrictBool


class Resposta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str
    resposta: Texto | Decisao


def criar_api(modelo: BaseLlm | None = None, pasta: Path = Path("var")) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        load_dotenv(".env")
        if modelo is None and not (
            os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        ):
            raise RuntimeError(
                "Configure GOOGLE_API_KEY no ambiente ou no arquivo .env."
            )
        pasta.mkdir(parents=True, exist_ok=True)
        politica = json.loads(Path("dados/politica.json").read_text(encoding="utf-8"))
        sistemas = os.getenv("NIMBUS_SISTEMAS_URL", "http://127.0.0.1:8100")
        diretorio = os.getenv("NIMBUS_DIRETORIO_URL", "http://127.0.0.1:8765/mcp")
        async with httpx.AsyncClient(
            base_url=sistemas, timeout=15, trust_env=False
        ) as cliente:
            fluxo = criar_fluxo(
                modelo or os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"),
                politica,
                diretorio,
                cliente,
            )
            app.state.pedidos = Pedidos(fluxo, str(pasta / "pedidos.sqlite3"))
            try:
                yield
            finally:
                await app.state.pedidos.runner.close()

    api = FastAPI(title="Esteira de acessos da Nimbus", lifespan=lifespan)

    async def obter(pedido_id: str):
        try:
            return await api.state.pedidos.obter(pedido_id)
        except PedidoInexistente:
            raise HTTPException(404, "Pedido não encontrado.") from None

    @api.post("/pedidos", status_code=201)
    async def abrir(entrada: Texto):
        return await api.state.pedidos.abrir(entrada.texto)

    @api.get("/pedidos/{pedido_id}")
    async def consultar(pedido_id: str):
        return apresentar(await obter(pedido_id))

    @api.get("/pedidos/{pedido_id}/trilha")
    async def trilha(pedido_id: str):
        return historico(await obter(pedido_id))[1]

    @api.post("/pedidos/{pedido_id}/respostas")
    async def responder(pedido_id: str, entrada: Resposta):
        try:
            return await api.state.pedidos.responder(
                pedido_id, entrada.pendencia_id, entrada.resposta.model_dump()
            )
        except PedidoInexistente:
            raise HTTPException(404, "Pedido não encontrado.") from None
        except PendenciaInvalida:
            raise HTTPException(
                409, "Pendência inexistente ou já respondida."
            ) from None
        except RespostaIncompativel:
            raise HTTPException(422, "Resposta incompatível com a pendência.") from None

    return api


app = criar_api()
