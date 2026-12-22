"""Projeção pública de um pedido, sem expor a sessão ou eventos internos."""


def apresentar(pedido_id: str, estado: dict, pendencia: dict | None) -> dict:
    pedido = estado.get("pedido", {})
    acessos = {"criados": [], "revogados": []}
    destino = "revogados" if pedido.get("tipo") == "desligamento" else "criados"
    acessos[destino] = estado.get("confirmados", [])
    situacao = "aguardando_resposta" if pendencia else estado.get("situacao", "falhou")
    return {
        "pedido_id": pedido_id,
        "situacao": situacao,
        "pendencia": pendencia,
        "pedido": pedido,
        "acessos": acessos,
    }
