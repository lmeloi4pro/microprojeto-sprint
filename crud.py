from sqlalchemy.orm import Session
import models, calculations

def criar_proposta(db: Session, cliente_id: int, veiculo_id: int, coberturas_ids: list[int]):
    cliente = db.get(models.Cliente, cliente_id)
    veiculo = db.get(models.Veiculo, veiculo_id)
    coberturas = [db.get(models.Cobertura, cid) for cid in coberturas_ids]
    total, detalhes = calculations.calcular_premio(veiculo, cliente, coberturas)
    proposta = models.Proposta(cliente_id=cliente_id, veiculo_id=veiculo_id, status="rascunho", premio_total=round(total, 2))
    db.add(proposta)
    db.flush()
    for c, premio in detalhes:
        db.add(models.PropostaCobertura(proposta_id=proposta.id, cobertura_id=c.id, premio_cobertura=round(premio,2)))
    db.commit()
    db.refresh(proposta)
    return proposta