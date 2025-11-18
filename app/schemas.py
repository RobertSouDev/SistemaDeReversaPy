from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional

class ReservaBase(BaseModel):
    local: str
    sala: str
    data_inicio: datetime
    data_fim: datetime
    responsavel: str
    cafe: Optional[bool] = False
    quantidade_cafe: Optional[int] = None
    descricao: Optional[str] = None

    @model_validator(mode='after')
    def validar_datas(self):
        if self.data_fim <= self.data_inicio:
            raise ValueError('data_fim deve ser posterior a data_inicio')
        return self

    @model_validator(mode='after')
    def validar_cafe(self):
        if self.cafe is True:
            if self.quantidade_cafe is None or self.quantidade_cafe <= 0:
                raise ValueError('quantidade_cafe é obrigatório e deve ser maior que 0 quando cafe é True')
        return self

class ReservaCreate(ReservaBase):
    pass

class ReservaUpdate(BaseModel):
    local: Optional[str] = None
    sala: Optional[str] = None
    data_inicio: Optional[datetime] = None
    data_fim: Optional[datetime] = None
    responsavel: Optional[str] = None
    cafe: Optional[bool] = None
    quantidade_cafe: Optional[int] = None
    descricao: Optional[str] = None

    @model_validator(mode='after')
    def validar_datas(self):
        if self.data_inicio and self.data_fim and self.data_fim <= self.data_inicio:
            raise ValueError('data_fim deve ser posterior a data_inicio')
        return self

    @model_validator(mode='after')
    def validar_cafe(self):
        if self.cafe is True:
            if self.quantidade_cafe is None or self.quantidade_cafe <= 0:
                raise ValueError('quantidade_cafe é obrigatório e deve ser maior que 0 quando cafe é True')
        return self

class ReservaResponse(ReservaBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True