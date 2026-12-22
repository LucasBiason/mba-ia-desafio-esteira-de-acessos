"""Composição da API local, do workflow e dos recursos compartilhados."""

import json
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI
from google.adk import Runner
from google.adk.apps.app import App
from google.adk.models import BaseLlm

from esteira.agents.leitor import leitor
from esteira.controllers.pedidos import Pedidos
from esteira.integrations.diretorio_mcp import conferir
from esteira.integrations.sistemas import atender
from esteira.observability.auditoria import Auditoria
from esteira.repositories.pedidos import RepositorioPedidos
from esteira.routes.pedidos import router
from esteira.workflows.fluxo import criar_fluxo


def criar_api(modelo: BaseLlm | None = None, pasta: Path = Path("var")) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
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
                agente=leitor(
                    modelo or os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
                ),
                politica=politica,
                conferir=partial(conferir, url=diretorio),
                atender=partial(atender, cliente),
            )
            aplicacao = App(name="esteira", root_agent=fluxo, plugins=[Auditoria()])
            repositorio = RepositorioPedidos(
                banco=str(pasta / "pedidos.sqlite3"),
                aplicacao=aplicacao.name,
                usuario="rh",
            )
            runner = Runner(app=aplicacao, session_service=repositorio.sessoes)
            app.state.pedidos = Pedidos(runner, repositorio)
            try:
                yield
            finally:
                await runner.close()

    api = FastAPI(title="Esteira de acessos da Nimbus", lifespan=lifespan)
    api.include_router(router)
    return api


app = criar_api()
