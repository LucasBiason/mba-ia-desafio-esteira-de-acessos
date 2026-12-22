from pydantic import BaseModel, ConfigDict, StrictBool


class Decisao(BaseModel):
    model_config = ConfigDict(extra="forbid")
    aprovado: StrictBool
