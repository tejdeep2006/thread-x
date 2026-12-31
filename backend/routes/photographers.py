from fastapi import APIRouter
from sqlalchemy.orm import Session
from database import SessionLocal
from models.photographer import Photographer

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/photographers")
def get_photographers():
    db: Session = next(get_db())
    return db.query(Photographer).all()

@router.post("/photographers")
def add_photographer(data: dict):
    db: Session = next(get_db())

    photographer = Photographer(
        name=data["name"],
        category=data["category"],
        location=data["location"],
        price=data["price"],
        rating=data["rating"]
    )

    db.add(photographer)
    db.commit()
    db.refresh(photographer)

    return {"message": "Photographer added"}
