from routes.user import router as user_router
from fastapi.staticfiles import StaticFiles
# from routes.upload import router as upload_router
from routes.photographer_profile import router as photographer_profile_router
from routes.admin import router as admin_router
from models.photographer import Photographer
from models.booking import Booking
from database import Base, engine
from models.user import User
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.photographers import router as photographer_router
from routes.bookings import router as booking_router
from routes.auth import router as auth_router

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router)

Base.metadata.create_all(bind=engine)

app.include_router(photographer_router)
app.include_router(booking_router)
app.include_router(auth_router)
app.include_router(admin_router)

app.include_router(photographer_profile_router)
# app.include_router(upload_router)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
def root():
    return {"message": "SnapRide backend is running"}
    # Server active
