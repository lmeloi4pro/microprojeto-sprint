from datetime import date
from pydantic import BaseModel
from typing import List

# ---- Clientes ----
class ClienteCreate(BaseModel):
    nome: str
    cpf: str
    data_nascimento: date

class ClienteOut(BaseModel):
    id: int
    nome: str
    cpf: str
    data_nascimento: date
    class Config:
        from_attributes = True

# ---- Veículos ----
class VeiculoCreate(BaseModel):
    cliente_id: int
    placa: str
    ano: int
    modelo: str
    uso: str
    valor_referencia: float

class VeiculoOut(BaseModel):
    id: int
    cliente_id: int
    placa: str
    ano: int
    modelo: str
    uso: str
    valor_referencia: float
    class Config:
        from_attributes = True

# ---- Coberturas ----
class CoberturaCreate(BaseModel):
    nome: str
    fator_base: float
    franquia_padrao: float

class CoberturaOut(BaseModel):
    id: int
    nome: str
    fator_base: float
    franquia_padrao: float
    class Config:
        from_attributes = True

# ---- Propostas ----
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