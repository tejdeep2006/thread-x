from sqlalchemy import Column, Integer, String, Float, ForeignKey
from database import Base

class Photographer(Base):
    __tablename__ = "photographers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)
    category = Column(String)
    location = Column(String)
    price = Column(Integer)
    rating = Column(Float, default=0.0)
    image_url = Column(String, default="")
    description = Column(String, default="")
