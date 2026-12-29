
from sqlmodel import SQLModel, create_engine
from app.models import (
    User,
    Train,
    Booking,
    RevokedToken,
    PasswordResetToken
)
from sqlalchemy import inspect, text

DATABASE_URL = "sqlite:///./railconnect.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

    with engine.connect() as connection:
        inspector = inspect(engine)
        columns = [
            column["name"]
            for column in inspector.get_columns("train")
        ]

        if "fare" not in columns:
            connection.execute(
                text("ALTER TABLE train ADD COLUMN fare FLOAT NOT NULL DEFAULT 0")
            )

        if "journey_date" not in columns:
            connection.execute(
                text("ALTER TABLE train ADD COLUMN journey_date VARCHAR NOT NULL DEFAULT ''")
            )

        if "is_active" not in columns:
            connection.execute(
                text("ALTER TABLE train ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT 1")
            )

        connection.commit()

    print("RailConnect database initialized!")