from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./snapride.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}, pool_size=20, max_overflow=30
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
