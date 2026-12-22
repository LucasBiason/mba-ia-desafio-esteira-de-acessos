from microservice_toolkit import error


class __RESOURCE_CLASS__Validator:
    def authorize(self, user: dict) -> None:
        if user.get("role") != "admin":
            raise error(403, "ADMIN_REQUIRED", "Operação restrita à administração.")

    def require_entity(self, entity):
        if entity is None:
            raise error(404, "__RESOURCE_UPPER___NOT_FOUND", "Registro não encontrado.")
        return entity

    def validate_code(self, repository, code: str, *, exclude_id: int | None = None) -> None:
        if repository.find_code(code, exclude_id=exclude_id) is not None:
            raise error(409, "__RESOURCE_UPPER___CONFLICT", "O código já está cadastrado.")
