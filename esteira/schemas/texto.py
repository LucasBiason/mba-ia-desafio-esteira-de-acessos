from pydantic import BaseModel, ConfigDict, Field


class Texto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    texto: str = Field(min_length=1, max_length=8000)
