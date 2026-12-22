"""A trilha ignora eventos que não pertencem ao protocolo de resposta humana."""

from google.adk import Event
from google.adk.sessions import Session
from google.genai import types

from esteira.observability.auditoria import historico


def evento_chamada(nome: str, identificador: str, longa: bool, horario: float) -> Event:
    argumentos = {
        "message": "Qual é o time da pessoa?",
        "payload": {"tipo": "dado_faltante", "campo": "time"},
    }
    return Event(
        author="esteira",
        timestamp=horario,
        long_running_tool_ids={identificador} if longa else None,
        content=types.Content(
            role="model",
            parts=[
                types.Part(
                    function_call=types.FunctionCall(
                        id=identificador, name=nome, args=argumentos
                    )
                )
            ],
        ),
    )


def evento_resposta(autor: str, identificador: str, horario: float) -> Event:
    return Event(
        author=autor,
        timestamp=horario,
        content=types.Content(
            role="user",
            parts=[
                types.Part(
                    function_response=types.FunctionResponse(
                        id=identificador,
                        name="adk_request_input",
                        response={"texto": "Dados"},
                    )
                )
            ],
        ),
    )


def test_historico_exige_chamada_de_pausa_e_resposta_do_usuario_correlacionada():
    sessao = Session(app_name="esteira", user_id="rh", id="pedido")
    sessao.events = [
        evento_resposta("user", "antiga", 1),
        evento_chamada("outra_ferramenta", "ferramenta", True, 2),
        evento_chamada("adk_request_input", "curta", False, 3),
        evento_chamada("adk_request_input", "correta", True, 4),
        evento_resposta("user", "outra", 5),
        evento_resposta("esteira", "correta", 6),
    ]

    pendencia, trilha = historico(sessao)

    assert pendencia is not None
    assert pendencia["id"] == "correta"
    assert [item["etapa"] for item in trilha] == ["pergunta_rh"]

    sessao.events.append(evento_resposta("user", "correta", 7))
    final, trilha = historico(sessao)

    assert final is None
    assert [item["etapa"] for item in trilha] == ["pergunta_rh", "resposta_rh"]
    assert trilha[-1]["detalhe"] == {"pendencia_id": "correta", "texto": "Dados"}
