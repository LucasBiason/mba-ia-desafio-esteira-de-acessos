from pydantic import BaseModel


class __RESOURCE_CLASS__Read(BaseModel):
    id: int
    code: str
    name: str
