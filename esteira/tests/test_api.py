"""Testes de contrato. Só a interpretação do modelo é controlada nos fluxos locais."""

import os

import httpx
import pytest
from fastapi.testclient import TestClient
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

from esteira.api import criar_api
from esteira.models.pedido import Pedido


class ModeloControlado(BaseLlm):
    model: str = "teste"
    extracoes: list[Pedido]

    async def generate_content_async(self, llm_request, stream=False):
        valor = self.extracoes.pop(0).model_dump_json()
        yield LlmResponse(
            content=types.Content(role="model", parts=[types.Part(text=valor)])
        )


def test_pedido_inexistente_e_corpos_invalidos(tmp_path):
    with TestClient(criar_api(ModeloControlado(extracoes=[]), tmp_path)) as api:
        assert api.get("/pedidos/ausente").status_code == 404
        assert api.get("/pedidos/ausente/trilha").status_code == 404
        resposta = {"pendencia_id": "x", "resposta": {"aprovado": True}}
        assert api.post("/pedidos/ausente/respostas", json=resposta).status_code == 404
        assert api.post("/pedidos", json={"texto": "  "}).status_code == 422
        assert (
            api.post("/pedidos", json={"texto": "x", "aprovado": True}).status_code
            == 422
        )


def test_retomada_rh_sem_escritas(tmp_path):
    incompleto = Pedido(tipo="admissao", pessoa=None, time=None, cargo=None, nivel=None)
    with TestClient(
        criar_api(ModeloControlado(extracoes=[incompleto]), tmp_path)
    ) as api:
        resposta = api.post("/pedidos", json={"texto": "Preciso de uma admissão"})
        assert resposta.status_code == 201
        resultado = resposta.json()
        assert resultado["situacao"] == "aguardando_resposta", resultado
        assert resultado["pendencia"]["tipo"] == "dado_faltante"
        assert resultado["acessos"] == {"criados": [], "revogados": []}
    with TestClient(
        criar_api(ModeloControlado(extracoes=[incompleto]), tmp_path)
    ) as api:
        url = f"/pedidos/{resultado['pedido_id']}"
        assert api.get(url).json() == resultado
        dados = {
            "pendencia_id": resultado["pendencia"]["id"],
            "resposta": {"aprovado": True},
        }
        assert api.post(url + "/respostas", json=dados).status_code == 422
        dados["resposta"] = {"texto": "Ainda não tenho o nome"}
        nova = api.post(url + "/respostas", json=dados).json()
        assert nova["pendencia"]["id"] != dados["pendencia_id"]
        assert api.post(url + "/respostas", json=dados).status_code == 409
        trilha = api.get(url + "/trilha").json()
        assert [e["etapa"] for e in trilha] == [
            "pedido_estruturado",
            "pergunta_rh",
            "resposta_rh",
            "pedido_estruturado",
            "pergunta_rh",
        ]


@pytest.mark.skipif(
    not os.getenv("TESTAR_NIMBUS"), reason="Exige simuladores dedicados"
)
@pytest.mark.parametrize("aprovar", [True, False])
def test_aprovacao_em_duas_instancias(tmp_path, aprovar):
    nome = "Aline Silva" if aprovar else "Alice Souza"
    pedido = Pedido(
        tipo="admissao",
        pessoa=nome,
        time="Plataforma",
        cargo="engenheira de software",
        nivel="sênior",
    )
    sistemas = os.getenv("NIMBUS_SISTEMAS_URL", "http://127.0.0.1:8100")
    with TestClient(criar_api(ModeloControlado(extracoes=[pedido]), tmp_path)) as api:
        texto = (
            f"Admissão de {nome}, engenheira de software sênior do time de Plataforma."
        )
        resultado = api.post("/pedidos", json={"texto": texto}).json()
        url = f"/pedidos/{resultado['pedido_id']}"
        antes = api.get(url + "/trilha").json()
        assert resultado["situacao"] == "aguardando_resposta", (resultado, antes)
        assert resultado["pendencia"]["gestor"]["nome"] == "Sofia Arantes"
        assert len(resultado["acessos"]["criados"]) == 8
        assert all(
            a["recurso"] not in ("infraestrutura", "deploy-producao")
            for a in resultado["acessos"]["criados"]
        )
    with TestClient(criar_api(ModeloControlado(extracoes=[]), tmp_path)) as api:
        assert api.get(url).json() == resultado
        assert api.get(url + "/trilha").json() == antes
        dados = {
            "pendencia_id": resultado["pendencia"]["id"],
            "resposta": {"aprovado": "true"},
        }
        assert api.post(url + "/respostas", json=dados).status_code == 422
        dados["resposta"] = {"aprovado": aprovar}
        final = api.post(url + "/respostas", json=dados).json()
        assert final["situacao"] == "concluido", (
            final,
            api.get(url + "/trilha").json(),
        )
        assert len(final["acessos"]["criados"]) == (10 if aprovar else 8)
        assert api.post(url + "/respostas", json=dados).status_code == 409
        trilha = api.get(url + "/trilha").json()
        assert trilha[: len(antes)] == antes
        assert sum(e["etapa"] == "decisao_gestor" for e in trilha) == 1
        assert any(
            e["etapa"] == "chamada_sistema" and e["detalhe"]["status"] == 200
            for e in trilha
        )
        email = nome.lower().replace(" ", ".") + "@nimbus.dev"
        estado = httpx.get(sistemas + "/admin/estado", params={"email": email}).json()
        assert ("infraestrutura" in estado["times_github"]) == aprovar
        assert (
            any(a["papel"] == "deploy-producao" for a in estado["papeis_nuvem"])
            == aprovar
        )
