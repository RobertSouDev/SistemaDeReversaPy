from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import Optional


class LocationBase(BaseModel):
    name: str
    description: Optional[str] = None


class LocationCreate(LocationBase):
    pass


class LocationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class LocationResponse(LocationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RoomBase(BaseModel):
    name: str
    location_id: int
    capacity: Optional[int] = None
    description: Optional[str] = None


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    name: Optional[str] = None
    location_id: Optional[int] = None
    capacity: Optional[int] = None
    description: Optional[str] = None


class RoomResponse(RoomBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReservationBase(BaseModel):
    location: str
    room: str
    start_datetime: datetime
    end_datetime: datetime
    responsible_person: str
    coffee: Optional[bool] = False
    coffee_quantity: Optional[int] = None
    description: Optional[str] = None

    @model_validator(mode='after')
    def validate_dates(self):
        if self.end_datetime < self.start_datetime:
            raise ValueError("end_datetime cannot be earlier than start_datetime")
        return self

    @model_validator(mode='after')
    def validate_coffee(self):
        if self.coffee is True:
            if self.coffee_quantity is None or self.coffee_quantity <= 0:
                raise ValueError("coffee_quantity is required and must be greater than 0 when coffee is True")
        return self


class ReservationCreate(ReservationBase):
    pass


class ReservationUpdate(BaseModel):
    location: Optional[str] = None
    room: Optional[str] = None
    start_datetime: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    responsible_person: Optional[str] = None
    coffee: Optional[bool] = None
    coffee_quantity: Optional[int] = None
    description: Optional[str] = None

    @model_validator(mode='after')
    def validate_dates(self):
        if self.start_datetime and self.end_datetime and self.end_datetime < self.start_datetime:
            raise ValueError("end_datetime cannot be earlier than start_datetime")
        return self

    @model_validator(mode='after')
    def validate_coffee(self):
        if self.coffee is True:
            if self.coffee_quantity is None or self.coffee_quantity <= 0:
                raise ValueError("coffee_quantity is required and must be greater than 0 when coffee is True")
        return self


class ReservationResponse(ReservationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True