from pydantic import BaseModel
from typing import List

class CoberturaSelecao(BaseModel):
    id: int

class PropostaCreate(BaseModel):
    cliente_id: int
    veiculo_id: int
    coberturas: List[int]

class PropostaOut(BaseModel):
    id: int
    premio_total: float
    status: str
    class Config:
        from_attributes = True