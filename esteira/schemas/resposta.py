from pydantic import BaseModel, ConfigDict

from .decisao import Decisao
from .texto import Texto


class Resposta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pendencia_id: str
    resposta: Texto | Decisao
