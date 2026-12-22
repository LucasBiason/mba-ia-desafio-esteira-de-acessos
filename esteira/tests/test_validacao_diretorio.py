"""Validação dos dados de RH na fronteira MCP, sem conexões externas."""

import asyncio

import pytest
from mcp.types import CallToolResult, TextContent

from esteira.integrations.diretorio_mcp import conferir
from esteira.models.pedido import Pedido
from esteira.policies.acesso import email_corporativo


@pytest.mark.parametrize(
    ("dados", "texto", "campo", "ferramentas"),
    [
        ({}, "Pedido", "tipo", []),
        ({"tipo": "admissao"}, "Admissão", "pessoa", []),
        (
            {"tipo": "admissao", "pessoa": "Ana Ramos"},
            "Admissão de outra pessoa",
            "pessoa",
            [],
        ),
        (
            {"tipo": "admissao", "pessoa": "123 Ramos"},
            "Admissão de 123 Ramos",
            "pessoa",
            [],
        ),
        (
            {"tipo": "admissao", "pessoa": "Ana Ramos"},
            "Admissão de Ana Ramos",
            "time",
            [],
        ),
        (
            {"tipo": "admissao", "pessoa": "Ana Ramos", "time": "Dados"},
            "Admissão de Ana Ramos",
            "time",
            [],
        ),
        (
            {"tipo": "admissao", "pessoa": "Ana Ramos", "time": "Jurídico"},
            "Admissão de Ana Ramos no Jurídico",
            "time",
            ["consultar_time"],
        ),
        (
            {"tipo": "desligamento", "pessoa": "Pessoa Inexistente"},
            "Desligamento Pessoa Inexistente",
            "pessoa",
            ["consultar_colaborador"],
        ),
        (
            {"tipo": "desligamento", "pessoa": "Pessoa Inativa"},
            "Desligamento Pessoa Inativa",
            "pessoa",
            ["consultar_colaborador"],
        ),
    ],
)
def test_validacao_recusa_dados_invalidos(
    diretorio_simulado, dados, texto, campo, ferramentas
):
    resultado = asyncio.run(
        conferir(Pedido.model_validate(dados), texto, "http://local/mcp")
    )

    assert resultado.campo == campo
    assert resultado.email is None
    assert [nome for nome, _ in diretorio_simulado.chamadas] == ferramentas
    if campo in ("tipo", "pessoa") and not dados.get("pessoa"):
        assert diretorio_simulado.inicializacoes == 0


@pytest.mark.parametrize(
    ("cargo", "nivel", "texto_perfil", "campo"),
    [
        (None, "pleno", "pleno", "cargo"),
        ("inventado", "pleno", "inventado pleno", "cargo"),
        ("engenheiro de dados", "pleno", "analista pleno", "cargo"),
        ("engenheiro de dados", None, "engenheiro de dados", "nivel"),
        ("engenheiro de dados", "trainee", "engenheiro de dados trainee", "nivel"),
        ("engenheiro de dados", "senior", "engenheiro de dados pleno", "nivel"),
    ],
)
def test_validacao_rejeita_perfil_sem_evidencia(
    diretorio_simulado, cargo, nivel, texto_perfil, campo
):
    pedido = Pedido(
        tipo="admissao", pessoa="Ana Ramos", time="Dados", cargo=cargo, nivel=nivel
    )

    resultado = asyncio.run(
        conferir(
            pedido, f"Admissão de Ana Ramos Dados {texto_perfil}", "http://local/mcp"
        )
    )

    assert resultado.campo == campo
    assert resultado.gestor is None
    assert diretorio_simulado.chamadas == [
        ("consultar_time", {"nome_ou_id": "Dados"}),
        ("listar_cargos", {}),
    ]


def test_validacao_normaliza_perfil_verificado(diretorio_simulado):
    pedido = Pedido(
        tipo="admissao",
        pessoa="Ana Ramos",
        time="Plataforma",
        cargo="engenheira de software",
        nivel="plena",
    )
    resultado = asyncio.run(
        conferir(
            pedido,
            "Admissão Ana Ramos Plataforma engenheira de software plena",
            "http://local/mcp",
        )
    )

    assert resultado.campo is None
    assert resultado.email == "ana.ramos@nimbus.dev"
    assert resultado.pedido.model_dump() == {
        "tipo": "admissao",
        "pessoa": "Ana Ramos",
        "time": "plataforma",
        "cargo": "engenheiro-de-software",
        "nivel": "pleno",
    }
    assert resultado.gestor == {
        "nome": "Sofia Arantes",
        "email": "sofia.arantes@nimbus.dev",
    }
    assert diretorio_simulado.inicializacoes == 1


def test_desligamento_confirma_colaborador_e_descarta_perfil_desnecessario(
    diretorio_simulado,
):
    pedido = Pedido(
        tipo="desligamento",
        pessoa="marcos.vale@nimbus.dev",
        time="Dados",
        cargo="analista",
        nivel="pleno",
    )

    resultado = asyncio.run(
        conferir(pedido, "Desligamento marcos.vale@nimbus.dev", "http://local/mcp")
    )

    assert resultado.campo is None
    assert resultado.email == "marcos.vale@nimbus.dev"
    assert resultado.pedido == Pedido(tipo="desligamento", pessoa="Marcos Vale")
    assert diretorio_simulado.chamadas == [
        ("consultar_colaborador", {"nome_ou_email": "marcos.vale@nimbus.dev"})
    ]


@pytest.mark.parametrize(
    "resposta",
    [
        CallToolResult(content=[], isError=True, structuredContent={}),
        CallToolResult(content=[TextContent(type="text", text="Texto sem estrutura")]),
    ],
    ids=["erro-mcp", "resultado-sem-estrutura"],
)
def test_validacao_rejeita_resposta_mcp_sem_contrato(diretorio_simulado, resposta):
    diretorio_simulado.resposta_forcada = resposta
    pedido = Pedido(tipo="desligamento", pessoa="Marcos Vale")

    with pytest.raises(RuntimeError, match="Diretório sem resultado estruturado"):
        asyncio.run(conferir(pedido, "Desligamento Marcos Vale", "http://local/mcp"))


def test_email_rejeita_partes_sem_letras():
    with pytest.raises(ValueError, match="Nome inválido"):
        email_corporativo("Ana 123")
