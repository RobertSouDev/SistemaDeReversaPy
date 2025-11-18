from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from typing import Optional
from . import models, schemas

# Funções CRUD para Reservas

def verificar_conflito_horario(
    db: Session,
    sala: str,
    data_inicio: datetime,
    data_fim: datetime,
    reserva_id_excluir: Optional[int] = None
) -> bool:
    """
    Verifica se há conflito de horário para uma sala.
    Retorna True se houver conflito, False caso contrário.
    """
    query = db.query(models.Reserva).filter(
        models.Reserva.sala == sala
    )
    
    # Excluir a própria reserva na atualização
    if reserva_id_excluir:
        query = query.filter(models.Reserva.id != reserva_id_excluir)
    
    # Verificar sobreposição de horários
    # Conflito ocorre quando:
    # - data_inicio da nova reserva está entre data_inicio e data_fim de uma reserva existente
    # - data_fim da nova reserva está entre data_inicio e data_fim de uma reserva existente
    # - nova reserva engloba completamente uma reserva existente
    conflitos = query.filter(
        or_(
            and_(
                models.Reserva.data_inicio <= data_inicio,
                models.Reserva.data_fim > data_inicio
            ),
            and_(
                models.Reserva.data_inicio < data_fim,
                models.Reserva.data_fim >= data_fim
            ),
            and_(
                models.Reserva.data_inicio >= data_inicio,
                models.Reserva.data_fim <= data_fim
            )
        )
    ).first()
    
    return conflitos is not None

def criar_reserva(db: Session, reserva: schemas.ReservaCreate):
    # Validar conflito de horário
    if verificar_conflito_horario(
        db=db,
        sala=reserva.sala,
        data_inicio=reserva.data_inicio,
        data_fim=reserva.data_fim
    ):
        raise ValueError("Conflito de horário detectado. Já existe uma reserva para esta sala no período especificado.")
    
    db_reserva = models.Reserva(**reserva.model_dump())
    db.add(db_reserva)
    db.commit()
    db.refresh(db_reserva)
    return db_reserva

def listar_reservas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    data: Optional[datetime] = None,
    sala: Optional[str] = None,
    local: Optional[str] = None,
    responsavel: Optional[str] = None
):
    query = db.query(models.Reserva)
    
    if data:
        query = query.filter(
            models.Reserva.data_inicio <= data,
            models.Reserva.data_fim >= data
        )
    
    if sala:
        query = query.filter(models.Reserva.sala == sala)
    
    if local:
        query = query.filter(models.Reserva.local == local)
    
    if responsavel:
        query = query.filter(models.Reserva.responsavel == responsavel)
    
    reservas = query.order_by(models.Reserva.data_inicio).offset(skip).limit(limit).all()
    return reservas

def obter_reserva_por_id(db: Session, reserva_id: int):
    return db.query(models.Reserva).filter(models.Reserva.id == reserva_id).first()

def atualizar_reserva(db: Session, reserva_id: int, reserva_update: schemas.ReservaUpdate):
    db_reserva = db.query(models.Reserva).filter(models.Reserva.id == reserva_id).first()
    
    if not db_reserva:
        return None
    
    update_data = reserva_update.model_dump(exclude_unset=True)
    
    # Determinar valores finais após atualização
    data_inicio = update_data.get('data_inicio', db_reserva.data_inicio)
    data_fim = update_data.get('data_fim', db_reserva.data_fim)
    sala = update_data.get('sala', db_reserva.sala)
    
    # Validar que data_fim seja posterior a data_inicio
    if data_fim <= data_inicio:
        raise ValueError("data_fim deve ser posterior a data_inicio")
    
    # Validar quantidade_cafe quando cafe é True
    cafe_final = update_data.get('cafe', db_reserva.cafe)
    quantidade_cafe_final = update_data.get('quantidade_cafe', db_reserva.quantidade_cafe)
    if cafe_final is True:
        if quantidade_cafe_final is None or quantidade_cafe_final <= 0:
            raise ValueError("quantidade_cafe é obrigatório e deve ser maior que 0 quando cafe é True")
    
    # Validar conflito de horário (excluindo a própria reserva)
    if verificar_conflito_horario(
        db=db,
        sala=sala,
        data_inicio=data_inicio,
        data_fim=data_fim,
        reserva_id_excluir=reserva_id
    ):
        raise ValueError("Conflito de horário detectado. Já existe uma reserva para esta sala no período especificado.")
    
    for field, value in update_data.items():
        setattr(db_reserva, field, value)
    
    db.commit()
    db.refresh(db_reserva)
    return db_reserva

def deletar_reserva(db: Session, reserva_id: int):
    db_reserva = db.query(models.Reserva).filter(models.Reserva.id == reserva_id).first()
    
    if db_reserva:
        db.delete(db_reserva)
        db.commit()
        return True
    return False