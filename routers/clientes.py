from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas, crud
from database import get_db

router = APIRouter(tags=["clientes"])

@router.post("/clientes", response_model=schemas.ClienteOut)
def criar_cliente(payload: schemas.ClienteCreate, db: Session = Depends(get_db)):
    return crud.criar_cliente(db, **payload.model_dump())

@router.get("/clientes", response_model=list[schemas.ClienteOut])
def listar_clientes(db: Session = Depends(get_db)):
    return crud.listar_clientes(db)