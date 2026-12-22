"""Operações de um ramo da esteira e reconciliação de efeitos incertos."""

import asyncio
from dataclasses import asdict
from datetime import UTC, datetime

import httpx

from esteira.models.acesso import Acesso, Sistema


class Ramo:
    def __init__(self, cliente: httpx.AsyncClient, sistema: Sistema, email: str):
        self.cliente = cliente
        self.sistema = sistema
        self.email = email
        self.chamadas: list[dict] = []
        self.confirmados: list[Acesso] = []

    async def _requisicao(
        self,
        metodo: str,
        caminho: str,
        recurso: str,
        *,
        corpo: dict | None = None,
        chave: str | None = None,
        consultar_antes: bool = False,
    ) -> dict:
        espera = 0.1
        while True:
            # A nuvem não aceita chave. Até um timeout pode encobrir uma gravação.
            if consultar_antes and any(
                a["papel"] == recurso for a in await self._papeis()
            ):
                return {}
            detalhe = {
                "sistema": self.sistema,
                "recurso": recurso,
                "metodo": metodo,
                "caminho": caminho,
                "email": self.email,
            }
            try:
                resposta = await self.cliente.request(
                    metodo,
                    caminho,
                    json=corpo,
                    headers={"Idempotency-Key": chave} if chave else {},
                )
            except httpx.TransportError as erro:
                detalhe["erro"] = type(erro).__name__
            else:
                detalhe["status"] = resposta.status_code
                if resposta.is_success:
                    return resposta.json() if resposta.content else {}
                if metodo == "DELETE" and resposta.status_code == 404:
                    return {}
                if (
                    caminho == "/email/contas"
                    and metodo == "POST"
                    and resposta.status_code == 409
                ):
                    return {}
                if (
                    resposta.status_code not in (408, 429)
                    and resposta.status_code < 500
                ):
                    resposta.raise_for_status()
            finally:
                self.chamadas.append(
                    {
                        "horario": datetime.now(UTC).isoformat(),
                        "etapa": "chamada_sistema",
                        "detalhe": detalhe,
                    }
                )
            await asyncio.sleep(espera)
            espera = min(espera * 2, 2.0)

    async def _papeis(self) -> list[dict]:
        dados = await self._requisicao(
            "GET", f"/nuvem/papeis?email={self.email}", "atribuições"
        )
        return [a for a in dados["atribuicoes"] if a["email"] == self.email]

    async def _conceder(self, acesso: Acesso) -> None:
        recurso = acesso.recurso
        corpo = {"email": self.email}
        match self.sistema:
            case "email":
                await self._requisicao("POST", "/email/contas", recurso, corpo=corpo)
            case "github":
                await self._requisicao(
                    "PUT", f"/github/times/{recurso}/membros/{self.email}", recurso
                )
            case "chat":
                await self._requisicao(
                    "POST",
                    f"/chat/canais/{recurso}/membros",
                    recurso,
                    corpo=corpo,
                    chave=f"admissao:{self.email}:{recurso}",
                )
            case "nuvem":
                await self._requisicao(
                    "POST",
                    "/nuvem/papeis",
                    recurso,
                    corpo={**corpo, "papel": recurso},
                    consultar_antes=True,
                )
            case _:
                # Protege a fronteira de execução mesmo quando o chamador
                # contorna o tipo estático Sistema.
                raise ValueError("Sistema não reconhecido.")
        self.confirmados.append(acesso)

    async def _revogar(self, recursos: list[Acesso]) -> None:
        if self.sistema == "nuvem":
            for atribuicao in await self._papeis():
                papel = atribuicao["papel"]
                await self._requisicao(
                    "DELETE", f"/nuvem/papeis/{atribuicao['id']}", papel
                )
                self.confirmados.append(Acesso("nuvem", papel))
            return

        if self.sistema == "email":
            contas = await self._requisicao("GET", "/email/contas", "conta")
            if self.email in contas["contas"]:
                await self._requisicao("DELETE", f"/email/contas/{self.email}", "conta")
                self.confirmados.append(Acesso("email", "conta"))
            return

        for acesso in recursos:
            recurso = acesso.recurso
            if self.sistema == "chat":
                caminho = f"/chat/canais/{recurso}/membros"
                dados = await self._requisicao("GET", caminho, recurso)
                presente = any(m["email"] == self.email for m in dados["registros"])
            elif self.sistema == "github":
                caminho = f"/github/times/{recurso}/membros"
                dados = await self._requisicao("GET", caminho, recurso)
                presente = self.email in dados["membros"]
            else:
                raise ValueError("Sistema não reconhecido.")
            if presente:
                await self._requisicao("DELETE", f"{caminho}/{self.email}", recurso)
                self.confirmados.append(acesso)

    async def executar(self, lote: list[Acesso], desligamento: bool) -> dict:
        recursos = [a for a in lote if a.sistema == self.sistema]
        falha = None
        try:
            async with asyncio.timeout(180):
                if desligamento:
                    await self._revogar(recursos)
                else:
                    for acesso in recursos:
                        await self._conceder(acesso)
        except (httpx.HTTPError, TimeoutError, ValueError, KeyError) as erro:
            falha = type(erro).__name__
        return {"acessos": [asdict(a) for a in self.confirmados], "falha": falha}


async def atender(
    cliente: httpx.AsyncClient,
    sistema: Sistema,
    email: str,
    lote: list[Acesso],
    desligamento: bool,
) -> tuple[dict, list[dict]]:
    """Isole as tentativas de cada ramo, inclusive na retomada do gestor."""
    ramo = Ramo(cliente, sistema, email)
    resultado = await ramo.executar(lote, desligamento)
    return resultado, ramo.chamadas
