from sqlalchemy.orm import Session
from fastapi import HTTPException
from datetime import datetime
import models, calculations

# ---- Clientes ----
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

# ---- Veículos ----
def criar_veiculo(db: Session, cliente_id: int, placa: str, ano: int, modelo: str, uso: str, valor_referencia: float):
    if not db.get(models.Cliente, cliente_id):
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    if db.query(models.Veiculo).filter(models.Veiculo.placa == placa).first():
        raise HTTPException(status_code=400, detail="Placa já cadastrada")
    vei = models.Veiculo(
        cliente_id=cliente_id,
        placa=placa.upper(),
        ano=ano,
        modelo=modelo,
        uso=uso.lower(),
        valor_referencia=valor_referencia
    )
    db.add(vei)
    db.commit()
    db.refresh(vei)
    return vei

# ---- Coberturas ----
def criar_cobertura(db: Session, nome: str, fator_base: float, franquia_padrao: float):
    c = models.Cobertura(nome=nome, fator_base=fator_base, franquia_padrao=franquia_padrao)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c

def listar_coberturas(db: Session):
    return db.query(models.Cobertura).all()

# ---- Propostas ----
def criar_proposta(db: Session, cliente_id: int, veiculo_id: int, coberturas_ids: list[int]):
    cliente = db.get(models.Cliente, cliente_id)
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    veiculo = db.get(models.Veiculo, veiculo_id)
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")
    if veiculo.cliente_id != cliente_id:
        raise HTTPException(status_code=400, detail="Veículo não pertence ao cliente")

    coberturas = []
    for cid in coberturas_ids:
        c = db.get(models.Cobertura, cid)
        if not c:
            raise HTTPException(status_code=404, detail=f"Cobertura {cid} não encontrada")
        coberturas.append(c)

    total, detalhes = calculations.calcular_premio(veiculo, cliente, coberturas)
    proposta = models.Proposta(
        cliente_id=cliente_id,
        veiculo_id=veiculo_id,
        status="rascunho",
        premio_total=round(total, 2)
    )
    db.add(proposta)
    db.flush()

    for c, premio in detalhes:
        db.add(models.PropostaCobertura(
            proposta_id=proposta.id,
            cobertura_id=c.id,
            premio_cobertura=round(premio, 2)
        ))

    db.commit()
    db.refresh(proposta)
    return proposta

def detalhar_proposta(db: Session, proposta_id: int):
    prop = db.get(models.Proposta, proposta_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    return prop

def emitir_proposta(db: Session, proposta_id: int):
    prop = db.get(models.Proposta, proposta_id)
    if not prop:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    if prop.status == "emitida":
        return prop
    # gera número de apólice (garantindo único). Simples: AP + ano + ID com 6 dígitos
    if not prop.numero_apolice:
        prop.numero_apolice = f"AP{datetime.utcnow():%Y}{prop.id:06d}"
    prop.status = "emitida"
    db.commit()
    db.refresh(prop)
    return prop

