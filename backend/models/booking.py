from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    photographer_id = Column(Integer, ForeignKey("photographers.id"))
    date = Column(String)
    location = Column(String)
    status = Column(String, default="pending")
