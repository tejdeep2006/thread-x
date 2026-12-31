from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models.user import User
from models.photographer import Photographer

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register")
def register(user: dict):
    db: Session = next(get_db())

    existing = db.query(User).filter(User.email == user["email"]).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(
        email=user["email"],
        password=user["password"],
        role=user["role"]
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    if user["role"] == "photographer":
        # Create a skeleton profile
        new_photographer = Photographer(
            user_id=new_user.id,
            name=user.get("name", user["email"].split("@")[0]), 
            category="General",
            location="Unknown",
            price=0,
            rating=0.0
        )
        db.add(new_photographer)
        db.commit()

    return {"message": "Registration successful", "user_id": new_user.id}

@router.post("/login")
def login(credentials: dict):
    db: Session = next(get_db())

    user = db.query(User).filter(
        User.email == credentials["email"],
        User.password == credentials["password"]
    ).first()

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    response = {
        "message": "Login successful",
        "role": user.role,
        "user_id": user.id,
        "photographer_id": None
    }

    if user.role == "photographer":
        photog = db.query(Photographer).filter(Photographer.user_id == user.id).first()
        if photog:
            response["photographer_id"] = photog.id

    return response
