from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas, crud
from database import get_db

router = APIRouter(tags=["coberturas"])

@router.post("/coberturas", response_model=schemas.CoberturaOut)
def criar_cobertura(payload: schemas.CoberturaCreate, db: Session = Depends(get_db)):
    return crud.criar_cobertura(db, **payload.model_dump())

@router.get("/coberturas", response_model=list[schemas.CoberturaOut])
def listar_coberturas(db: Session = Depends(get_db)):
    return crud.listar_coberturas(db)