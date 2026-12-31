from database import SessionLocal, Base, engine
from models.user import User
from models.photographer import Photographer
from models.booking import Booking

Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Seed users
users = [
    {"email": "user@example.com", "password": "pass123", "role": "user"},
    {"email": "photo@example.com", "password": "pass123", "role": "photographer"},
    {"email": "admin@example.com", "password": "pass123", "role": "admin"},
]

for user_data in users:
    existing = db.query(User).filter(User.email == user_data["email"]).first()
    if not existing:
        user = User(**user_data)
        db.add(user)
        db.commit()
        db.refresh(user)
        if user.role == "photographer":
            photog = Photographer(
                user_id=user.id,
                name=user.email.split("@")[0].capitalize(),
                category="Photography",
                location="Sample City",
                price=100,
                rating=4.5
            )
            db.add(photog)

db.commit()
db.close()

print("Seeded users and photographers")