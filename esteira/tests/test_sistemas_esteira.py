import asyncio

import httpx
import pytest

from esteira.integrations.sistemas import Ramo
from esteira.models.acesso import Acesso


def test_nuvem_reconcilia_timeout_sem_segundo_post():
    gravados = []

    def tratar(req):
        if req.method == "GET":
            return httpx.Response(200, json={"atribuicoes": gravados})
        gravados.append({"email": "a.b@nimbus.dev", "papel": "leitura"})
        raise httpx.ReadTimeout("resposta perdida")

    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            ramo = Ramo(cliente, "nuvem", "a.b@nimbus.dev")
            resultado = await ramo.executar([Acesso("nuvem", "leitura")], False)
            assert resultado["falha"] is None
            assert len(gravados) == 1
            assert [c["detalhe"]["metodo"] for c in ramo.chamadas] == [
                "GET",
                "POST",
                "GET",
            ]
            assert ramo.chamadas[1]["detalhe"]["erro"] == "ReadTimeout"

    asyncio.run(executar())


@pytest.mark.parametrize(("status", "sucesso"), [(409, True), (422, False)])
def test_email_distingue_conflito_de_erro_permanente(status, sucesso):
    async def executar():
        transporte = httpx.MockTransport(lambda req: httpx.Response(status))
        async with httpx.AsyncClient(
            transport=transporte, base_url="http://local"
        ) as cliente:
            ramo = Ramo(cliente, "email", "a.b@nimbus.dev")
            resultado = await ramo.executar([Acesso("email", "conta")], False)
            assert bool(resultado["acessos"]) == sucesso
            assert len(ramo.chamadas) == 1

    asyncio.run(executar())


def test_github_e_chat_respeitam_o_contrato_e_chave_idempotente():
    from esteira.integrations.sistemas import atender

    chamadas = []

    def tratar(req):
        chamadas.append(req)
        return httpx.Response(204)

    async def executar():
        lote = [Acesso("github", "dados"), Acesso("chat", "geral")]
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            github, trilha_github = await atender(
                cliente, "github", "a.b@nimbus.dev", lote, False
            )
            chat, trilha_chat = await atender(
                cliente, "chat", "a.b@nimbus.dev", lote, False
            )

        assert github == {
            "acessos": [{"sistema": "github", "recurso": "dados"}],
            "falha": None,
        }
        assert chat == {
            "acessos": [{"sistema": "chat", "recurso": "geral"}],
            "falha": None,
        }
        assert trilha_github[0]["detalhe"]["status"] == 204
        assert trilha_chat[0]["detalhe"]["status"] == 204

    asyncio.run(executar())
    assert chamadas[0].method == "PUT"
    assert chamadas[0].url.path == "/github/times/dados/membros/a.b@nimbus.dev"
    assert "idempotency-key" not in chamadas[0].headers
    assert chamadas[1].method == "POST"
    assert chamadas[1].url.path == "/chat/canais/geral/membros"
    assert chamadas[1].headers["idempotency-key"] == "admissao:a.b@nimbus.dev:geral"
    assert chamadas[1].content == b'{"email":"a.b@nimbus.dev"}'


@pytest.mark.parametrize("status", [408, 429, 503])
def test_retry_de_chat_preserva_chave_em_falha_transitoria(monkeypatch, status):
    from unittest.mock import AsyncMock

    espera = AsyncMock()
    monkeypatch.setattr("esteira.integrations.sistemas.asyncio.sleep", espera)
    chamadas = []

    def tratar(req):
        chamadas.append(req)
        return httpx.Response(status if len(chamadas) == 1 else 201, json={})

    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            ramo = Ramo(cliente, "chat", "a.b@nimbus.dev")
            resultado = await ramo.executar([Acesso("chat", "geral")], False)
            assert resultado == {
                "acessos": [{"sistema": "chat", "recurso": "geral"}],
                "falha": None,
            }
            assert [c["detalhe"]["status"] for c in ramo.chamadas] == [status, 201]

    asyncio.run(executar())
    espera.assert_awaited_once_with(0.1)
    assert (
        chamadas[0].headers["idempotency-key"] == chamadas[1].headers["idempotency-key"]
    )


def test_nuvem_nao_repete_atribuicao_existente_e_filtra_outros_colaboradores():
    chamadas = []

    def tratar(req):
        chamadas.append(req)
        assert req.method == "GET", "Atribuição existente não pode gerar novo POST"
        return httpx.Response(
            200,
            json={
                "atribuicoes": [
                    {"email": "a.b@nimbus.dev", "papel": "leitura"},
                    {"email": "outro@nimbus.dev", "papel": "administrador"},
                ]
            },
        )

    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            ramo = Ramo(cliente, "nuvem", "a.b@nimbus.dev")
            assert await ramo.executar([Acesso("nuvem", "leitura")], False) == {
                "acessos": [{"sistema": "nuvem", "recurso": "leitura"}],
                "falha": None,
            }

    asyncio.run(executar())
    assert len(chamadas) == 1
    assert chamadas[0].url.params["email"] == "a.b@nimbus.dev"


@pytest.mark.parametrize("presente", [True, False])
@pytest.mark.parametrize("sistema", ["email", "github", "chat", "nuvem"])
def test_revogacao_remove_apenas_acesso_confirmado_da_pessoa(sistema, presente):
    from esteira.integrations.sistemas import atender

    email = "a.b@nimbus.dev"
    recurso = "conta" if sistema == "email" else "dados"
    outros = "outra.pessoa@nimbus.dev"
    caminhos = {
        "email": ("/email/contas", f"/email/contas/{email}"),
        "github": (
            "/github/times/dados/membros",
            f"/github/times/dados/membros/{email}",
        ),
        "chat": ("/chat/canais/dados/membros", f"/chat/canais/dados/membros/{email}"),
        "nuvem": ("/nuvem/papeis", "/nuvem/papeis/2"),
    }
    consulta, remocao = caminhos[sistema]
    registros = {
        "email": {"contas": [outros] + ([email] if presente else [])},
        "github": {"membros": [outros] + ([email] if presente else [])},
        "chat": {
            "registros": [{"email": outros}] + ([{"email": email}] if presente else [])
        },
        "nuvem": {
            "atribuicoes": [{"email": outros, "id": "1", "papel": "dados"}]
            + ([{"email": email, "id": "2", "papel": "dados"}] if presente else [])
        },
    }
    chamadas = []

    def tratar(req):
        chamadas.append((req.method, req.url.path))
        if req.method == "GET":
            assert req.url.path == consulta
            return httpx.Response(200, json=registros[sistema])
        assert presente and req.method == "DELETE" and req.url.path == remocao
        return httpx.Response(404)  # Outra execução já concluiu a remoção.

    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            resultado, trilha = await atender(
                cliente, sistema, email, [Acesso(sistema, recurso)], True
            )

        assert resultado["falha"] is None
        assert resultado["acessos"] == (
            [{"sistema": sistema, "recurso": recurso}] if presente else []
        )
        assert [c["detalhe"]["status"] for c in trilha] == (
            [200, 404] if presente else [200]
        )

    asyncio.run(executar())
    assert chamadas == [("GET", consulta)] + ([("DELETE", remocao)] if presente else [])


@pytest.mark.parametrize(
    ("resposta", "falha"),
    [
        (httpx.Response(200, json={}), "KeyError"),
        (httpx.Response(200, content=b"\xff-nao-json"), "UnicodeDecodeError"),
    ],
)
def test_revogacao_reporta_falhas_de_contrato_sem_efeitos(resposta, falha):
    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(lambda req: resposta),
            base_url="http://local",
        ) as cliente:
            ramo = Ramo(cliente, "email", "a.b@nimbus.dev")
            assert await ramo.executar([], True) == {"acessos": [], "falha": falha}

    asyncio.run(executar())


@pytest.mark.parametrize("desligamento", [False, True])
def test_sistema_desconhecido_nao_confirma_efeito(desligamento):
    from typing import cast

    from esteira.models.acesso import Sistema

    desconhecido = cast(Sistema, "desconhecido")

    def tratar(req):
        pytest.fail("Sistema desconhecido não deve efetuar chamadas HTTP")

    async def executar():
        async with httpx.AsyncClient(
            transport=httpx.MockTransport(tratar), base_url="http://local"
        ) as cliente:
            ramo = Ramo(cliente, desconhecido, "a.b@nimbus.dev")
            resultado = await ramo.executar(
                [Acesso(desconhecido, "conta")], desligamento
            )

        assert resultado == {"acessos": [], "falha": "ValueError"}
        assert ramo.chamadas == []

    asyncio.run(executar())
