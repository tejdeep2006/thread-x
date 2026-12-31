from fastapi import APIRouter
from sqlalchemy.orm import Session
from database import SessionLocal
from models.booking import Booking

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/book")
def book_photographer(booking: dict):
    db: Session = next(get_db())

    # booking dict must now include user_id key from frontend context
    new_booking = Booking(
        user_id=booking.get("user_id"), 
        photographer_id=booking["photographer_id"],
        date=booking["date"],
        location=booking["location"],
        status="pending"
    )

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return {"message": "Booking request sent", "status": "pending", "id": new_booking.id}

@router.get("/bookings/photographer/{photographer_id}")
def get_photographer_bookings(photographer_id: int):
    db: Session = next(get_db())
    return db.query(Booking).filter(Booking.photographer_id == photographer_id).all()

@router.get("/bookings/user/{user_id}")
def get_user_bookings(user_id: int):
    db: Session = next(get_db())
    return db.query(Booking).filter(Booking.user_id == user_id).all()

@router.post("/photographer/bookings/{booking_id}/accept")
def accept_booking(booking_id: int):
    db: Session = next(get_db())
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        return {"error": "Booking not found"}

    booking.status = "accepted"
    db.commit()
    return {"message": "Booking accepted"}

@router.post("/photographer/bookings/{booking_id}/reject")
def reject_booking(booking_id: int):
    db: Session = next(get_db())
    booking = db.query(Booking).filter(Booking.id == booking_id).first()

    if not booking:
        return {"error": "Booking not found"}

    booking.status = "rejected"
    db.commit()
    return {"message": "Booking rejected"}
