from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from . import crud, schemas
from .services.database import get_db

router = APIRouter()


@router.post("/locations", response_model=schemas.LocationResponse, status_code=201)
def create_location(location: schemas.LocationCreate, db: Session = Depends(get_db)):
    return crud.create_location(db=db, location=location)


@router.get("/locations", response_model=List[schemas.LocationResponse])
def list_locations(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
    db: Session = Depends(get_db)
):
    return crud.list_locations(db=db, skip=skip, limit=limit)


@router.get("/locations/{location_id}", response_model=schemas.LocationResponse)
def get_location(location_id: int, db: Session = Depends(get_db)):
    location = crud.get_location_by_id(db, location_id=location_id)
    if location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    return location


@router.put("/locations/{location_id}", response_model=schemas.LocationResponse)
def update_location(location_id: int, location_update: schemas.LocationUpdate, db: Session = Depends(get_db)):
    location = crud.update_location(db, location_id=location_id, location_update=location_update)
    if location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    return location


@router.patch("/locations/{location_id}", response_model=schemas.LocationResponse)
def partial_update_location(location_id: int, location_update: schemas.LocationUpdate, db: Session = Depends(get_db)):
    location = crud.update_location(db, location_id=location_id, location_update=location_update)
    if location is None:
        raise HTTPException(status_code=404, detail="Location not found")
    return location


@router.delete("/locations/{location_id}", status_code=200)
def delete_location(location_id: int, db: Session = Depends(get_db)):
    success = crud.delete_location(db, location_id=location_id)
    if not success:
        raise HTTPException(status_code=404, detail="Location not found")
    return {"message": "Location deleted successfully"}


@router.post("/rooms", response_model=schemas.RoomResponse, status_code=201)
def create_room(room: schemas.RoomCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_room(db=db, room=room)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/rooms", response_model=List[schemas.RoomResponse])
def list_rooms(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
    location_id: Optional[int] = Query(None, description="Filter by location id"),
    name: Optional[str] = Query(None, description="Filter by room name"),
    db: Session = Depends(get_db)
):
    return crud.list_rooms(
        db=db,
        skip=skip,
        limit=limit,
        location_id=location_id,
        name=name
    )


@router.get("/rooms/{room_id}", response_model=schemas.RoomResponse)
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = crud.get_room_by_id(db, room_id=room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.put("/rooms/{room_id}", response_model=schemas.RoomResponse)
def update_room(room_id: int, room_update: schemas.RoomUpdate, db: Session = Depends(get_db)):
    try:
        room = crud.update_room(db, room_id=room_id, room_update=room_update)
        if room is None:
            raise HTTPException(status_code=404, detail="Room not found")
        return room
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/rooms/{room_id}", response_model=schemas.RoomResponse)
def partial_update_room(room_id: int, room_update: schemas.RoomUpdate, db: Session = Depends(get_db)):
    try:
        room = crud.update_room(db, room_id=room_id, room_update=room_update)
        if room is None:
            raise HTTPException(status_code=404, detail="Room not found")
        return room
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/rooms/{room_id}", status_code=200)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    success = crud.delete_room(db, room_id=room_id)
    if not success:
        raise HTTPException(status_code=404, detail="Room not found")
    return {"message": "Room deleted successfully"}


@router.post("/reservas", response_model=schemas.ReservationResponse, status_code=201)
def create_reservation(reservation: schemas.ReservationCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_reservation(db=db, reservation=reservation)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/reservas", response_model=List[schemas.ReservationResponse])
def list_reservations(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=100, description="Maximum number of records to return"),
    reference_datetime: Optional[datetime] = Query(None, description="Filter by specific datetime (ISO 8601)"),
    room: Optional[str] = Query(None, description="Filter by room name"),
    location: Optional[str] = Query(None, description="Filter by location"),
    responsible_person: Optional[str] = Query(None, description="Filter by responsible person"),
    db: Session = Depends(get_db)
):
    reservations = crud.list_reservations(
        db=db,
        skip=skip,
        limit=limit,
        reference_datetime=reference_datetime,
        room=room,
        location=location,
        responsible_person=responsible_person
    )
    return reservations


@router.get("/reservas/{reservation_id}", response_model=schemas.ReservationResponse)
def get_reservation(reservation_id: int, db: Session = Depends(get_db)):
    reservation = crud.get_reservation_by_id(db, reservation_id=reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation


@router.put("/reservas/{reservation_id}", response_model=schemas.ReservationResponse)
def update_reservation(reservation_id: int, reservation_update: schemas.ReservationUpdate, db: Session = Depends(get_db)):
    try:
        updated_reservation = crud.update_reservation(db, reservation_id=reservation_id, reservation_update=reservation_update)
        if updated_reservation is None:
            raise HTTPException(status_code=404, detail="Reservation not found")
        return updated_reservation
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.patch("/reservas/{reservation_id}", response_model=schemas.ReservationResponse)
def partial_update_reservation(reservation_id: int, reservation_update: schemas.ReservationUpdate, db: Session = Depends(get_db)):
    try:
        updated_reservation = crud.update_reservation(db, reservation_id=reservation_id, reservation_update=reservation_update)
        if updated_reservation is None:
            raise HTTPException(status_code=404, detail="Reservation not found")
        return updated_reservation
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.delete("/reservas/{reservation_id}", status_code=200)
def delete_reservation(reservation_id: int, db: Session = Depends(get_db)):
    success = crud.delete_reservation(db, reservation_id=reservation_id)
    if not success:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return {"message": "Reservation deleted successfully"}