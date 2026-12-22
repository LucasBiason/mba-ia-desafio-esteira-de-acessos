"""Configuração por nomes; valores sensíveis pertencem ao ambiente."""
import os


REQUIRED_SECRETS = tuple(name.strip() for name in os.environ.get("REQUIRED_SECRETS", "").split(",") if name.strip())


def database_url() -> str:
    value = os.environ.get("DATABASE_URL", "")
    if not value:
        raise RuntimeError("Configuração obrigatória ausente: DATABASE_URL.")
    return value
