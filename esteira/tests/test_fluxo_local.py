"""Fluxo real ADK, API e persistência local com fronteiras externas controladas."""

from dataclasses import asdict
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from google.adk import Event

from esteira import api as modulo_api
from esteira.api import criar_api
from esteira.models.acesso import Acesso
from esteira.models.pedido import Pedido


@pytest.fixture
def sistemas_simulados(monkeypatch):
    """A política produz os lotes; o dublê registra somente o efeito recebido."""
    operacoes = []
    estado = {"falha": None}

    async def atender(cliente, sistema, email, lote, desligamento):
        acessos = [asdict(a) for a in lote if a.sistema == sistema]
        operacoes.append((sistema, email, acessos, desligamento))
        falha = "HTTPStatusError" if estado["falha"] == sistema else None
        return {"acessos": [] if falha else acessos, "falha": falha}, [
            {
                "horario": datetime.now(UTC).isoformat(),
                "etapa": "chamada_sistema",
                "detalhe": {"sistema": sistema, "status": 422 if falha else 200},
            }
        ]

    monkeypatch.setattr(modulo_api, "atender", atender)
    return operacoes, estado


@pytest.mark.parametrize("aprovar", [True, False], ids=["aprovado", "recusado"])
def test_fluxo_aprovacao_local_em_sessoes_reabertas(
    tmp_path, modelo_controlado, diretorio_simulado, sistemas_simulados, aprovar
):
    pedido = Pedido(
        tipo="admissao",
        pessoa="Ana Ramos",
        time="Plataforma",
        cargo="engenheira de software",
        nivel="sênior",
    )
    with TestClient(criar_api(modelo_controlado([pedido]), tmp_path)) as api:
        resultado = api.post(
            "/pedidos",
            json={
                "texto": "Admissão Ana Ramos Plataforma engenheira de software sênior"
            },
        ).json()
        url = f"/pedidos/{resultado['pedido_id']}"
        assert resultado["situacao"] == "aguardando_resposta"
        assert resultado["pendencia"]["gestor"]["nome"] == "Sofia Arantes"
        assert len(resultado["acessos"]["criados"]) == 8
        assert resultado["pendencia"]["acessos"] == [
            asdict(Acesso("github", "infraestrutura")),
            asdict(Acesso("nuvem", "deploy-producao")),
        ]
        antes = api.get(url + "/trilha").json()

    with TestClient(criar_api(modelo_controlado([]), tmp_path)) as api:
        assert api.get(url).json() == resultado
        resposta = {
            "pendencia_id": resultado["pendencia"]["id"],
            "resposta": {"aprovado": aprovar},
        }
        final = api.post(url + "/respostas", json=resposta).json()
        assert final["situacao"] == "concluido"
        assert final["pendencia"] is None
        assert len(final["acessos"]["criados"]) == (10 if aprovar else 8)
        assert api.post(url + "/respostas", json=resposta).status_code == 409
        trilha = api.get(url + "/trilha").json()
        assert trilha[: len(antes)] == antes
        decisoes = [item for item in trilha if item["etapa"] == "decisao_gestor"]
        assert len(decisoes) == 1
        assert decisoes[0]["detalhe"]["aprovado"] is aprovar

    operacoes, _ = sistemas_simulados
    assert len(operacoes) == (8 if aprovar else 4)
    assert {email for _, email, _, _ in operacoes} == {"ana.ramos@nimbus.dev"}


def test_correcao_rh_preserva_campos_e_concede_perfil(
    tmp_path, modelo_controlado, diretorio_simulado, sistemas_simulados
):
    incompleto = Pedido(
        tipo="admissao", pessoa="Ana Ramos", cargo="engenheira de dados", nivel="plena"
    )
    inventado = Pedido(time="Plataforma", pessoa="Outra Pessoa")
    correto = Pedido(time="Dados", pessoa="Outra Pessoa")
    with TestClient(
        criar_api(modelo_controlado([incompleto, inventado, correto]), tmp_path)
    ) as api:
        resultado = api.post(
            "/pedidos", json={"texto": "Admissão Ana Ramos engenheira de dados plena"}
        ).json()
        url = f"/pedidos/{resultado['pedido_id']}/respostas"
        assert resultado["pendencia"]["campo"] == "time"
        assert sistemas_simulados[0] == []
        resposta = {
            "pendencia_id": resultado["pendencia"]["id"],
            "resposta": {"texto": "Ainda não sei"},
        }
        nova = api.post(url, json=resposta).json()
        assert nova["pedido"].get("time") is None
        assert nova["pedido"]["pessoa"] == "Ana Ramos"
        assert nova["pendencia"]["campo"] == "time"
        assert sistemas_simulados[0] == []

        resposta = {
            "pendencia_id": nova["pendencia"]["id"],
            "resposta": {"texto": "Dados"},
        }
        final = api.post(url, json=resposta).json()

        assert final["situacao"] == "concluido"
        assert final["pedido"]["time"] == "dados"
        assert final["pedido"]["pessoa"] == "Ana Ramos"
        assert len(final["acessos"]["criados"]) == 8


def test_desligamento_encaminha_abrangencia_e_identidade_validada(
    tmp_path, modelo_controlado, diretorio_simulado, sistemas_simulados
):
    extracao = Pedido(tipo="desligamento", pessoa="marcos.vale@nimbus.dev")
    with TestClient(criar_api(modelo_controlado([extracao]), tmp_path)) as api:
        resultado = api.post(
            "/pedidos", json={"texto": "Desligamento marcos.vale@nimbus.dev"}
        ).json()

    assert resultado["situacao"] == "concluido"
    assert resultado["pedido"] == Pedido(
        tipo="desligamento", pessoa="Marcos Vale"
    ).model_dump(exclude_none=True)
    assert resultado["acessos"]["criados"] == []
    assert {"sistema": "github", "recurso": "infraestrutura"} in resultado["acessos"][
        "revogados"
    ]
    operacoes, _ = sistemas_simulados
    assert {sistema for sistema, _, _, _ in operacoes} == {
        "email",
        "github",
        "chat",
        "nuvem",
    }
    assert {email for _, email, _, _ in operacoes} == {"marcos.vale@nimbus.dev"}
    assert all(desligamento for _, _, _, desligamento in operacoes)


def test_falha_de_ramo_mantem_sucessos_sem_pedir_aprovacao(
    tmp_path, modelo_controlado, diretorio_simulado, sistemas_simulados
):
    sistemas_simulados[1]["falha"] = "nuvem"
    pedido = Pedido(
        tipo="admissao",
        pessoa="Ana Ramos",
        time="Plataforma",
        cargo="engenheira de software",
        nivel="sênior",
    )
    with TestClient(criar_api(modelo_controlado([pedido]), tmp_path)) as api:
        resultado = api.post(
            "/pedidos",
            json={
                "texto": "Admissão Ana Ramos Plataforma engenheira de software sênior"
            },
        ).json()
        trilha = api.get(f"/pedidos/{resultado['pedido_id']}/trilha").json()

    assert resultado["situacao"] == "falhou"
    assert resultado["pendencia"] is None
    assert len(resultado["acessos"]["criados"]) == 5
    assert all(a["sistema"] != "nuvem" for a in resultado["acessos"]["criados"])
    assert [e["detalhe"] for e in trilha if e["etapa"] == "falha"] == [
        {"atender_nuvem": "HTTPStatusError"}
    ]


@pytest.mark.parametrize("falha", ["evento", "provedor"])
def test_falha_adk_persiste_apenas_metadados_seguros(
    tmp_path, modelo_controlado, monkeypatch, falha
):
    class ErroProvedor(RuntimeError):
        code = 429

    async def executar(**kwargs):
        if falha == "provedor":
            raise ErroProvedor("dado-ficticio-que-nao-deve-vazar")
        yield Event(author="esteira", error_code="erro")

    with TestClient(criar_api(modelo_controlado([]), tmp_path)) as api:
        monkeypatch.setattr(api.app.state.pedidos.runner, "run_async", executar)
        resultado = api.post("/pedidos", json={"texto": "Solicitação"}).json()
        trilha = api.get(f"/pedidos/{resultado['pedido_id']}/trilha").json()

    assert resultado["situacao"] == "falhou"
    assert resultado["pendencia"] is None
    assert resultado["acessos"] == {"criados": [], "revogados": []}
    esperado = (
        {"erro": "RuntimeError"}
        if falha == "evento"
        else {"erro": "ErroProvedor", "codigo": 429}
    )
    assert [e["detalhe"] for e in trilha if e["etapa"] == "falha"] == [esperado]
    assert "dado-ficticio-que-nao-deve-vazar" not in str(trilha)


def test_api_exige_credencial_em_execucao_sem_modelo_controlado(tmp_path, monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(modulo_api, "load_dotenv", lambda _: None)

    with (
        pytest.raises(RuntimeError, match="Configure GOOGLE_API_KEY"),
        TestClient(criar_api(pasta=tmp_path)),
    ):
        pytest.fail("O aplicativo sem credencial não deve iniciar")
