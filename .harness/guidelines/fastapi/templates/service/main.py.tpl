"""Composição HTTP; preparação de dados é um comando separado."""
from microservice_toolkit import Database, create_app

__IDENTITY_IMPORT__
from .parameters import REQUIRED_SECRETS, database_url
from .repositories.__RESOURCE___repository import __RESOURCE_CLASS__Repository
from .routers.__RESOURCE___router import create_router


database = Database(database_url)
app = create_app(
    title="__SERVICE_TITLE__",
    service_name="__SERVICE_NAME__",
    verifier=verify_identity,
    protected_paths=("/__RESOURCE_PLURAL__",),
    required_secrets=REQUIRED_SECRETS,
)
app.include_router(create_router(lambda: __RESOURCE_CLASS__Repository(database)))
