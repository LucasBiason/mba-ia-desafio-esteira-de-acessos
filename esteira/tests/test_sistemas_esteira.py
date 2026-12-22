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
