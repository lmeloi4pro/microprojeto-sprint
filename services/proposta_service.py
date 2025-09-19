from sqlalchemy.orm import Session
import models, calculations
from fastapi import HTTPException
from datetime import datetime

def calcular_gravar_proposta(db: Session, cliente_id: int, veiculo_id: int, coberturas_ids: list[int]) -> models.Proposta:
    cliente = db.get(models.Cliente, cliente_id)
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
    veiculo = db.get(models.Veiculo, veiculo_id)
    if not veiculo:
        raise HTTPException(status_code=404, detail="Veículo não encontrado")
    if veiculo.cliente_id != cliente_id:
        raise HTTPException(status_code=400, detail="Veículo não pertence ao cliente")

    cob_objs: list[models.Cobertura] = []
    for cid in coberturas_ids:
        c = db.get(models.Cobertura, cid)
        if not c:
            raise HTTPException(status_code=404, detail=f"Cobertura {cid} não encontrada")
        cob_objs.append(c)

    total, detalhes = calculations.calcular_premio(veiculo, cliente, cob_objs)

    prop = models.Proposta(
        cliente_id=cliente_id,
        veiculo_id=veiculo_id,
        status="rascunho",
        premio_total=round(total, 2)
    )
    db.add(prop)
    db.flush()

    for c, premio in detalhes:
        db.add(models.PropostaCobertura(
            proposta_id=prop.id,
            cobertura_id=c.id,
            premio_cobertura=round(premio, 2)
        ))
    db.commit()
    db.refresh(prop)
    return prop

def detalhar(db: Session, proposta_id: int) -> models.Proposta:
    p = db.get(models.Proposta, proposta_id)
    if not p:
        raise HTTPException(status_code=404, detail="Proposta não encontrada")
    return p

def emitir(db: Session, proposta_id: int) -> models.Proposta:
    p = detalhar(db, proposta_id)
    if p.status != "emitida":
        if not p.numero_apolice:
            p.numero_apolice = f"AP{datetime.utcnow():%Y}{p.id:06d}"
        p.status = "emitida"
        db.commit()
        db.refresh(p)
    return p