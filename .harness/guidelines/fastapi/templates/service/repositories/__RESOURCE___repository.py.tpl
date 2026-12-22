from microservice_toolkit import Repository, error
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..models.__RESOURCE__ import __RESOURCE_CLASS__


class __RESOURCE_CLASS__Repository(Repository):
    def __exit__(self, exception_type, exception, traceback):
        try:
            result = super().__exit__(exception_type, exception, traceback)
        except IntegrityError as failure:
            self._raise_constraint_error(failure)
        if isinstance(exception, IntegrityError):
            self._raise_constraint_error(exception)
        return result

    def _raise_constraint_error(self, failure: IntegrityError) -> None:
        original = failure.orig
        constraint = getattr(getattr(original, "diag", None), "constraint_name", None)
        unique = constraint == "uq___RESOURCE___code" or getattr(original, "sqlite_errorname", None) == "SQLITE_CONSTRAINT_UNIQUE"
        if unique:
            raise error(409, "__RESOURCE_UPPER___CONFLICT", "O código já está cadastrado.") from failure
        raise failure

    def read(self, identity: int):
        return self.get(__RESOURCE_CLASS__, identity)

    def read_for_update(self, identity: int):
        return self.get(__RESOURCE_CLASS__, identity, with_for_update=True)

    def update_fields(self, entity, *, code: str, name: str):
        entity.code, entity.name = code, name
        self.flush()
        return entity

    def list_all(self):
        return self.list(select(__RESOURCE_CLASS__).order_by(__RESOURCE_CLASS__.id))

    def find_code(self, code: str, *, exclude_id: int | None = None):
        statement = select(__RESOURCE_CLASS__).where(__RESOURCE_CLASS__.code == code)
        if exclude_id is not None:
            statement = statement.where(__RESOURCE_CLASS__.id != exclude_id)
        return self.first(statement)
