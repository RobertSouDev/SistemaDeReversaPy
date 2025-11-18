from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from . import crud, schemas
from .services.database import get_db

router = APIRouter()

# Endpoints para Reservas

@router.post("/reservas", response_model=schemas.ReservaResponse, status_code=201)
def criar_reserva(reserva: schemas.ReservaCreate, db: Session = Depends(get_db)):
    try:
        return crud.criar_reserva(db=db, reserva=reserva)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.get("/reservas", response_model=List[schemas.ReservaResponse])
def listar_reservas(
    skip: int = Query(0, ge=0, description="Número de registros para pular"),
    limit: int = Query(100, ge=1, le=100, description="Número máximo de registros a retornar"),
    data: Optional[datetime] = Query(None, description="Filtrar por data específica (formato ISO 8601)"),
    sala: Optional[str] = Query(None, description="Filtrar por nome da sala"),
    local: Optional[str] = Query(None, description="Filtrar por localização"),
    responsavel: Optional[str] = Query(None, description="Filtrar por responsável"),
    db: Session = Depends(get_db)
):
    reservas = crud.listar_reservas(
        db=db,
        skip=skip,
        limit=limit,
        data=data,
        sala=sala,
        local=local,
        responsavel=responsavel
    )
    return reservas

@router.get("/reservas/{id}", response_model=schemas.ReservaResponse)
def obter_reserva(id: int, db: Session = Depends(get_db)):
    reserva = crud.obter_reserva_por_id(db, reserva_id=id)
    if reserva is None:
        raise HTTPException(status_code=404, detail="Reserva não encontrada")
    return reserva

@router.put("/reservas/{id}", response_model=schemas.ReservaResponse)
def atualizar_reserva(id: int, reserva_update: schemas.ReservaUpdate, db: Session = Depends(get_db)):
    try:
        reserva_atualizada = crud.atualizar_reserva(db, reserva_id=id, reserva_update=reserva_update)
        if reserva_atualizada is None:
            raise HTTPException(status_code=404, detail="Reserva não encontrada")
        return reserva_atualizada
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.patch("/reservas/{id}", response_model=schemas.ReservaResponse)
def atualizar_reserva_patch(id: int, reserva_update: schemas.ReservaUpdate, db: Session = Depends(get_db)):
    try:
        reserva_atualizada = crud.atualizar_reserva(db, reserva_id=id, reserva_update=reserva_update)
        if reserva_atualizada is None:
            raise HTTPException(status_code=404, detail="Reserva não encontrada")
        return reserva_atualizada
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

@router.delete("/reservas/{id}", status_code=200)
def deletar_reserva(id: int, db: Session = Depends(get_db)):
    sucesso = crud.deletar_reserva(db, reserva_id=id)
    if not sucesso:
        raise HTTPException(status_code=404, detail="Reserva não encontrada")
    return {"message": "Reserva excluída com sucesso"}