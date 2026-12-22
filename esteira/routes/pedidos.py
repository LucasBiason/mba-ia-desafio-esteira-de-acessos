"""Traduza JSON e falhas do caso de uso para o contrato HTTP da Nimbus."""

from collections.abc import Awaitable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from esteira.controllers.pedidos import Pedidos
from esteira.errors.pedido_inexistente import PedidoInexistente
from esteira.errors.pendencia_invalida import PendenciaInvalida
from esteira.errors.resposta_incompativel import RespostaIncompativel
from esteira.schemas.resposta import Resposta
from esteira.schemas.texto import Texto

router = APIRouter(prefix="/pedidos")


async def _pedidos(request: Request) -> Pedidos:
    return request.app.state.pedidos


Controlador = Annotated[Pedidos, Depends(_pedidos)]


async def _resultado[T](operacao: Awaitable[T]) -> T:
    try:
        return await operacao
    except PedidoInexistente:
        raise HTTPException(404, "Pedido não encontrado.") from None
    except PendenciaInvalida:
        raise HTTPException(409, "Pendência inexistente ou já respondida.") from None
    except RespostaIncompativel:
        raise HTTPException(422, "Resposta incompatível com a pendência.") from None


@router.post("", status_code=201, response_model=None)
async def abrir(entrada: Texto, pedidos: Controlador) -> dict:
    return await pedidos.abrir(entrada.texto)


@router.get("/{pedido_id}", response_model=None)
async def consultar(pedido_id: str, pedidos: Controlador) -> dict:
    return await _resultado(pedidos.consultar(pedido_id))


@router.get("/{pedido_id}/trilha", response_model=None)
async def trilha(pedido_id: str, pedidos: Controlador) -> list[dict]:
    return await _resultado(pedidos.trilha(pedido_id))


@router.post("/{pedido_id}/respostas", response_model=None)
async def responder(pedido_id: str, entrada: Resposta, pedidos: Controlador) -> dict:
    return await _resultado(
        pedidos.responder(
            pedido_id, entrada.pendencia_id, entrada.resposta.model_dump()
        )
    )
