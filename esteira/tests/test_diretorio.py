import asyncio
import os

import pytest

from esteira.agents.leitor import leitor
from esteira.integrations.diretorio_mcp import conferir
from esteira.models.pedido import Pedido
from esteira.validators.diretorio import respaldado


def test_extracao_sem_autoridade_de_acesso():
    agente = leitor("gemini-3.1-flash-lite")
    assert agente.tools == []
    assert agente.output_schema is Pedido
    assert set(agente.output_schema.model_fields) == {
        "tipo",
        "pessoa",
        "time",
        "cargo",
        "nivel",
    }
    assert respaldado("engenheiro-de-software", "Engenheira de software plena")
    assert not respaldado("Dados", "Admitir analista de produto pleno")
    assert not respaldado("Risco", "Área de riscos e auditoria")


@pytest.mark.skipif(not os.getenv("TESTAR_MCP"), reason="Exige nimbus-diretorio local")
@pytest.mark.parametrize(
    ("tipo", "pessoa", "time", "cargo", "nivel", "campo"),
    [
        (
            "admissao",
            "Ana Ramos",
            "Plataforma",
            "engenheira de software",
            "plena",
            None,
        ),
        (
            "admissao",
            "Ana Ramos",
            "Jurídico",
            "engenheiro de software",
            "pleno",
            "time",
        ),
        ("admissao", "Ana Ramos", None, "analista de produto", "pleno", "time"),
        ("admissao", "Ana Ramos", "Dados", "inventado", "pleno", "cargo"),
        ("admissao", "Ana Ramos", "Dados", "engenheiro de dados", "trainee", "nivel"),
        ("desligamento", "Pessoa Inexistente", None, None, None, "pessoa"),
        ("desligamento", "priscila.alencar@nimbus.dev", None, None, None, None),
    ],
)
def test_conferencia_mcp(tipo, pessoa, time, cargo, nivel, campo):
    pedido = Pedido(tipo=tipo, pessoa=pessoa, time=time, cargo=cargo, nivel=nivel)
    texto = " ".join(filter(None, (tipo, pessoa, time, cargo, nivel)))
    resultado = asyncio.run(
        conferir(
            pedido,
            texto,
            os.getenv("NIMBUS_DIRETORIO_URL", "http://127.0.0.1:8765/mcp"),
        )
    )
    assert resultado.campo == campo
    if campo:
        assert resultado.email is None
    elif tipo == "admissao":
        assert resultado.pedido.cargo == "engenheiro-de-software"
        assert resultado.pedido.nivel == "pleno"
        assert resultado.email == "ana.ramos@nimbus.dev"
        assert resultado.gestor is not None
        assert resultado.gestor["nome"] == "Sofia Arantes"
    else:
        assert resultado.email == "priscila.alencar@nimbus.dev"
        assert resultado.pedido.pessoa == "Priscila Alencar"
