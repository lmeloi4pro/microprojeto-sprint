from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import models, schemas, crud
from database import Base, engine, get_db

app = FastAPI(title="Seguro API")

@app.on_event("startup")
def init():
    Base.metadata.create_all(bind=engine)

@app.post("/propostas", response_model=schemas.PropostaOut)
def criar_proposta(payload: schemas.PropostaCreate, db: Session = Depends(get_db)):
    proposta = crud.criar_proposta(db, payload.cliente_id, payload.veiculo_id, payload.coberturas)
    return proposta

@app.get("/health")
def health():
    return {"ok": True}