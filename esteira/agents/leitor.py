"""O agente interpreta texto. Seu esquema não expõe acessos ou aprovações."""

from importlib.resources import files

from google.adk import Agent
from google.adk.models import BaseLlm
from google.adk.models.google_llm import Gemini
from google.genai import types

from esteira.models.pedido import Pedido

INSTRUCAO = (
    files("esteira").joinpath("config", "prompts", "ler_pedido.txt").read_text(encoding="utf-8")
)


def leitor(modelo: str | BaseLlm) -> Agent:
    if isinstance(modelo, str):
        modelo = Gemini(
            model=modelo,
            retry_options=types.HttpRetryOptions(attempts=2, initial_delay=1),
        )
    return Agent(
        name="ler_pedido",
        model=modelo,
        mode="single_turn",
        instruction=INSTRUCAO,
        output_schema=Pedido,
        generate_content_config=types.GenerateContentConfig(
            http_options=types.HttpOptions(timeout=60_000),
        ),
    )
