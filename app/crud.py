from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime
from typing import Optional
from . import models, schemas


# Location CRUD
def create_location(db: Session, location: schemas.LocationCreate):
    db_location = models.Location(**location.model_dump())
    db.add(db_location)
    db.commit()
    db.refresh(db_location)
    return db_location


def list_locations(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Location).order_by(models.Location.name).offset(skip).limit(limit).all()


def get_location_by_id(db: Session, location_id: int):
    return db.query(models.Location).filter(models.Location.id == location_id).first()


def update_location(db: Session, location_id: int, location_update: schemas.LocationUpdate):
    db_location = db.query(models.Location).filter(models.Location.id == location_id).first()

    if not db_location:
        return None

    update_data = location_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_location, field, value)

    db.commit()
    db.refresh(db_location)
    return db_location


def delete_location(db: Session, location_id: int):
    db_location = db.query(models.Location).filter(models.Location.id == location_id).first()

    if db_location:
        db.delete(db_location)
        db.commit()
        return True
    return False


# Room CRUD
def create_room(db: Session, room: schemas.RoomCreate):
    location = get_location_by_id(db, room.location_id)
    if not location:
        raise ValueError("Location not found")

    db_room = models.Room(**room.model_dump())
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room


def list_rooms(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    location_id: Optional[int] = None,
    name: Optional[str] = None
):
    query = db.query(models.Room)

    if location_id is not None:
        query = query.filter(models.Room.location_id == location_id)

    if name:
        query = query.filter(models.Room.name == name)

    return query.order_by(models.Room.name).offset(skip).limit(limit).all()


def get_room_by_id(db: Session, room_id: int):
    return db.query(models.Room).filter(models.Room.id == room_id).first()


def update_room(db: Session, room_id: int, room_update: schemas.RoomUpdate):
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()

    if not db_room:
        return None

    update_data = room_update.model_dump(exclude_unset=True)

    new_location_id = update_data.get("location_id")
    if new_location_id is not None:
        location = get_location_by_id(db, new_location_id)
        if not location:
            raise ValueError("Location not found")

    for field, value in update_data.items():
        setattr(db_room, field, value)

    db.commit()
    db.refresh(db_room)
    return db_room


def delete_room(db: Session, room_id: int):
    db_room = db.query(models.Room).filter(models.Room.id == room_id).first()

    if db_room:
        db.delete(db_room)
        db.commit()
        return True
    return False


# Reservation CRUD
def check_time_conflict(
    db: Session,
    room: str,
    start_datetime: datetime,
    end_datetime: datetime,
    exclude_reservation_id: Optional[int] = None
) -> bool:
    """
    Check if there is a time conflict for a given room.
    Returns True if there is a conflict, False otherwise.
    """
    query = db.query(models.Reservation).filter(
        models.Reservation.room == room
    )

    if exclude_reservation_id:
        query = query.filter(models.Reservation.id != exclude_reservation_id)

    conflicts = query.filter(
        or_(
            and_(
                models.Reservation.start_datetime < end_datetime,
                models.Reservation.end_datetime > start_datetime
            ),
            models.Reservation.end_datetime == start_datetime,
            models.Reservation.start_datetime == end_datetime,
        )
    ).first()

    return conflicts is not None


def create_reservation(db: Session, reservation: schemas.ReservationCreate):
    if check_time_conflict(
        db=db,
        room=reservation.room,
        start_datetime=reservation.start_datetime,
        end_datetime=reservation.end_datetime
    ):
        raise ValueError("Time conflict detected. There is already a reservation for this room in the specified period.")

    db_reservation = models.Reservation(**reservation.model_dump())
    db.add(db_reservation)
    db.commit()
    db.refresh(db_reservation)
    return db_reservation


def list_reservations(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    reference_datetime: Optional[datetime] = None,
    room: Optional[str] = None,
    location: Optional[str] = None,
    responsible_person: Optional[str] = None
):
    query = db.query(models.Reservation)

    if reference_datetime:
        query = query.filter(
            models.Reservation.start_datetime <= reference_datetime,
            models.Reservation.end_datetime >= reference_datetime
        )

    if room:
        query = query.filter(models.Reservation.room == room)

    if location:
        query = query.filter(models.Reservation.location == location)

    if responsible_person:
        query = query.filter(models.Reservation.responsible_person == responsible_person)

    reservations = query.order_by(models.Reservation.start_datetime).offset(skip).limit(limit).all()
    return reservations


def get_reservation_by_id(db: Session, reservation_id: int):
    return db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()


def update_reservation(db: Session, reservation_id: int, reservation_update: schemas.ReservationUpdate):
    db_reservation = db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()

    if not db_reservation:
        return None

    update_data = reservation_update.model_dump(exclude_unset=True)

    start_datetime = update_data.get("start_datetime", db_reservation.start_datetime)
    end_datetime = update_data.get("end_datetime", db_reservation.end_datetime)
    room = update_data.get("room", db_reservation.room)

    if end_datetime < start_datetime:
        raise ValueError("end_datetime cannot be earlier than start_datetime")

    final_coffee = update_data.get("coffee", db_reservation.coffee)
    final_coffee_quantity = update_data.get("coffee_quantity", db_reservation.coffee_quantity)
    if final_coffee is True:
        if final_coffee_quantity is None or final_coffee_quantity <= 0:
            raise ValueError("coffee_quantity is required and must be greater than 0 when coffee is True")

    if check_time_conflict(
        db=db,
        room=room,
        start_datetime=start_datetime,
        end_datetime=end_datetime,
        exclude_reservation_id=reservation_id
    ):
        raise ValueError("Time conflict detected. There is already a reservation for this room in the specified period.")

    for field, value in update_data.items():
        setattr(db_reservation, field, value)

    db.commit()
    db.refresh(db_reservation)
    return db_reservation


def delete_reservation(db: Session, reservation_id: int):
    db_reservation = db.query(models.Reservation).filter(models.Reservation.id == reservation_id).first()

    if db_reservation:
        db.delete(db_reservation)
        db.commit()
        return True
    return False