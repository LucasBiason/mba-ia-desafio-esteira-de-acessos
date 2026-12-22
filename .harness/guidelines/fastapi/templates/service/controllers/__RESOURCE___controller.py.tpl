from ..models.__RESOURCE__ import __RESOURCE_CLASS__
from ..serializers.__RESOURCE___serializer import __RESOURCE_CLASS__Serializer
from ..validators.__RESOURCE___validator import __RESOURCE_CLASS__Validator


class __RESOURCE_CLASS__Controller:
    def __init__(self, repository_factory):
        self.repository_factory = repository_factory
        self.validator = __RESOURCE_CLASS__Validator()
        self.serializer = __RESOURCE_CLASS__Serializer()

    def create(self, user: dict, data):
        self.validator.authorize(user)
        with self.repository_factory() as repository:
            self.validator.validate_code(repository, data.code)
            entity = __RESOURCE_CLASS__(code=data.code, name=data.name)
            repository.add(entity)
            return self.serializer.serialize(entity)

    def list(self, user: dict):
        self.validator.authorize(user)
        with self.repository_factory() as repository:
            return [self.serializer.serialize(entity) for entity in repository.list_all()]

    def read(self, user: dict, identity: int):
        self.validator.authorize(user)
        with self.repository_factory() as repository:
            entity = self.validator.require_entity(repository.read(identity))
            return self.serializer.serialize(entity)

    def update(self, user: dict, identity: int, data):
        self.validator.authorize(user)
        with self.repository_factory() as repository:
            entity = self.validator.require_entity(repository.read_for_update(identity))
            self.validator.validate_code(repository, data.code, exclude_id=identity)
            repository.update_fields(entity, code=data.code, name=data.name)
            return self.serializer.serialize(entity)

    def delete(self, user: dict, identity: int) -> None:
        self.validator.authorize(user)
        with self.repository_factory() as repository:
            entity = self.validator.require_entity(repository.read_for_update(identity))
            repository.delete(entity)
