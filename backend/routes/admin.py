from fastapi import APIRouter
from sqlalchemy.orm import Session
from database import SessionLocal
from models.user import User
from models.photographer import Photographer
from models.booking import Booking

router = APIRouter(prefix="/admin")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/stats")
def get_admin_stats():
    db: Session = next(get_db())

    total_users = db.query(User).filter(User.role == "user").count()
    total_photographers = db.query(User).filter(User.role == "photographer").count()
    total_bookings = db.query(Booking).count()
    accepted = db.query(Booking).filter(Booking.status == "accepted").count()
    rejected = db.query(Booking).filter(Booking.status == "rejected").count()

    return {
        "total_users": total_users,
        "total_photographers": total_photographers,
        "total_bookings": total_bookings,
        "accepted": accepted,
        "rejected": rejected
    }
