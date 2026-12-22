from typing import Any

from ..schemas.__RESOURCE___read import __RESOURCE_CLASS__Read


class __RESOURCE_CLASS__Serializer:
    @staticmethod
    def serialize(entity: Any) -> __RESOURCE_CLASS__Read:
        return __RESOURCE_CLASS__Read(id=entity.id, code=entity.code, name=entity.name)
