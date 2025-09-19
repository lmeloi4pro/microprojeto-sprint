from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import schemas, crud
from database import get_db

router = APIRouter(tags=["veiculos"])

@router.post("/veiculos", response_model=schemas.VeiculoOut)
def criar_veiculo(payload: schemas.VeiculoCreate, db: Session = Depends(get_db)):
    return crud.criar_veiculo(db, **payload.model_dump())