from sqlmodel import create_engine, Session
import os

# SQLite database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./cab_booking.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Dependency to get DB session
def get_db():
    with Session(engine) as session:
        yield session
