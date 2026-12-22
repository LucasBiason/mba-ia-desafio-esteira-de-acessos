"""Preparação explícita e idempotente de tabelas de um serviço novo."""
from microservice_toolkit import Base, Database

from .models.__RESOURCE__ import __RESOURCE_CLASS__
from .parameters import database_url


def prepare(database=None) -> None:
    database = database if database is not None else Database(database_url)
    Base.metadata.create_all(database.engine, tables=[__RESOURCE_CLASS__.__table__])


if __name__ == "__main__":
    prepare()
