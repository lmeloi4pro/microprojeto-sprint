from sqlalchemy.orm import Session
from fastapi import HTTPException
import models
from services import proposta_service

def criar_cliente(db: Session, nome: str, cpf: str, data_nascimento):
    if db.query(models.Cliente).filter(models.Cliente.cpf == cpf).first():
        raise HTTPException(status_code=400, detail="CPF já cadastrado")
    cli = models.Cliente(nome=nome, cpf=cpf, data_nascimento=data_nascimento)
    db.add(cli)
    db.commit()
    db.refresh(cli)
    return cli

def listar_clientes(db: Session):
    return db.query(models.Cliente).all()

def criar_veiculo(db: Session, cliente_id: int, placa: str, ano: int, modelo: str, uso: str, valor_referencia: float):
    if not db.get(models.Cliente, cliente_id):
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    if db.query(models.Veiculo).filter(models.Veiculo.placa == placa).first():
        raise HTTPException(status_code=400, detail="Placa já cadastrada")
    v = models.Veiculo(
        cliente_id=cliente_id,
        placa=placa.upper(),
        ano=ano,
        modelo=modelo,
        uso=uso.lower(),
        valor_referencia=valor_referencia
    )
    db.add(v)
    db.commit()
    db.refresh(v)
    return v

def criar_cobertura(db: Session, nome: str, fator_base: float, franquia_padrao: float):
    c = models.Cobertura(nome=nome, fator_base=fator_base, franquia_padrao=franquia_padrao)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def listar_coberturas(db: Session):
    return db.query(models.Cobertura).all()

def criar_proposta(db: Session, cliente_id: int, veiculo_id: int, coberturas_ids: list[int]):
    return proposta_service.calcular_gravar_proposta(db, cliente_id, veiculo_id, coberturas_ids)

def detalhar_proposta(db: Session, proposta_id: int):
    return proposta_service.detalhar(db, proposta_id)

def emitir_proposta(db: Session, proposta_id: int):
    return proposta_service.emitir(db, proposta_id)