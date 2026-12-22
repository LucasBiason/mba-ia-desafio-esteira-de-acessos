"""Dublês locais de fronteiras externas usadas pelos testes da aplicação."""

from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from typing import Any

import pytest
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types
from mcp.types import CallToolResult

from esteira.integrations import diretorio_mcp
from esteira.models.pedido import Pedido


@dataclass
class DiretorioSimulado:
    chamadas: list[tuple[str, dict[str, str]]] = field(default_factory=list)
    inicializacoes: int = 0
    resposta_forcada: CallToolResult | None = None

    async def consultar(
        self, ferramenta: str, argumentos: dict[str, str]
    ) -> CallToolResult:
        self.chamadas.append((ferramenta, argumentos))
        if self.resposta_forcada is not None:
            return self.resposta_forcada
        match ferramenta:
            case "consultar_colaborador":
                identidade = argumentos["nome_ou_email"]
                resultado: dict[str, Any]
                if identidade in ("Marcos Vale", "marcos.vale@nimbus.dev"):
                    resultado = {
                        "encontrado": True,
                        "nome": "Marcos Vale",
                        "email": "marcos.vale@nimbus.dev",
                        "situacao": "ativo",
                    }
                elif identidade == "Pessoa Inativa":
                    resultado = {"encontrado": True, "situacao": "inativo"}
                else:
                    resultado = {"encontrado": False}
            case "consultar_time":
                time = argumentos["nome_ou_id"].lower()
                resultado = {
                    "encontrado": time in ("plataforma", "dados"),
                    "id": time,
                    "gestor": {
                        "nome": "Sofia Arantes",
                        "email": "sofia.arantes@nimbus.dev",
                    },
                }
            case "listar_cargos":
                resultado = {
                    "cargos": [
                        {
                            "id": "engenheiro-de-software",
                            "nome": "Engenheiro de software",
                        },
                        {"id": "engenheiro-de-dados", "nome": "Engenheiro de dados"},
                    ],
                    "niveis": ["junior", "pleno", "senior"],
                }
            case _:
                raise AssertionError(f"Ferramenta inesperada: {ferramenta}")
        return CallToolResult(content=[], structuredContent=resultado)


@pytest.fixture
def diretorio_simulado(monkeypatch):
    """Conserva o código MCP real e duplica somente o transporte/socket."""
    diretorio = DiretorioSimulado()

    @asynccontextmanager
    async def transporte(url):
        assert url.endswith("/mcp")
        yield object(), object(), None

    class Sessao:
        def __init__(self, leitura, escrita):
            self.leitura = leitura
            self.escrita = escrita

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def initialize(self):
            diretorio.inicializacoes += 1

        async def call_tool(self, ferramenta, argumentos):
            return await diretorio.consultar(ferramenta, argumentos)

    monkeypatch.setattr(diretorio_mcp, "streamable_http_client", transporte)
    monkeypatch.setattr(diretorio_mcp, "ClientSession", Sessao)
    return diretorio


class ModeloControlado(BaseLlm):
    model: str = "teste"
    extracoes: list[Pedido]

    async def generate_content_async(self, llm_request, stream=False):
        valor = self.extracoes.pop(0).model_dump_json()
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=valor)])
        )


@pytest.fixture
def modelo_controlado():
    """Fornece extrações conhecidas ao Runner e ao workflow reais."""

    def criar(extracoes):
        return ModeloControlado(extracoes=extracoes)

    return criar
