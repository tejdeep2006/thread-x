from fastapi import APIRouter
from sqlalchemy.orm import Session
from database import SessionLocal
from models.photographer import Photographer
from models.booking import Booking

router = APIRouter(prefix="/user")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/photographers")
def list_photographers():
    db: Session = next(get_db())
    return db.query(Photographer).all()
@router.get("/bookings")
def get_user_bookings():
    db: Session = next(get_db())
    return db.query(Booking).all()