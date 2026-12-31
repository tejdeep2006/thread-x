from fastapi import APIRouter
from sqlalchemy.orm import Session
from database import SessionLocal
from models.photographer import Photographer

router = APIRouter(prefix="/photographer")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/profile/{photographer_id}")
def get_profile(photographer_id: int):
    db: Session = next(get_db())
    profile = db.query(Photographer).filter(Photographer.id == photographer_id).first()
    return profile

@router.post("/profile/{photographer_id}")
def update_profile(photographer_id: int, data: dict):
    db: Session = next(get_db())

    profile = db.query(Photographer).filter(Photographer.id == photographer_id).first()
    if not profile:
        return {"error": "Photographer not found"}
    
    # Update fields
    for key, value in data.items():
        if hasattr(profile, key):
             setattr(profile, key, value)

    db.commit()
    return {"message": "Profile saved successfully"}
