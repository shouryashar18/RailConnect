from sqlmodel import SQLModel, create_engine
from app.models import User, Train , Booking

DATABASE_URL = "sqlite:///./railconnect.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    print("RailConnect database initialized!")