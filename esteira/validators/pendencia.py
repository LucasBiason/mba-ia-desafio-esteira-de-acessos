"""Correlacione a resposta com a única pendência ativa do pedido."""

from esteira.errors.pendencia_invalida import PendenciaInvalida
from esteira.errors.resposta_incompativel import RespostaIncompativel


def validar(pendencia: dict | None, pendencia_id: str, resposta: dict) -> None:
    """Rejeite IDs consumidos, de outro pedido ou respostas de outro tipo."""
    if not pendencia or pendencia["id"] != pendencia_id:
        raise PendenciaInvalida
    campo = "aprovado" if pendencia["tipo"] == "aprovacao" else "texto"
    if campo not in resposta:
        raise RespostaIncompativel
