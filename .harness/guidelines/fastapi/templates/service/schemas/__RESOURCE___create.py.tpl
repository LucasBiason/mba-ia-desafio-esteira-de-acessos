from microservice_toolkit import RequestSchema
from pydantic import Field


class __RESOURCE_CLASS__Create(RequestSchema):
    code: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
