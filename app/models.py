from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime , timezone



class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    full_name: str
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_admin: bool = Field(default=False)

    created_at: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc)
)

class Train(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    train_number: str = Field(unique=True, index=True)
    train_name: str

    source: str
    destination: str

    total_seats: int
    available_seats: int

    departure_time: str
    arrival_time: str

class Booking(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: int = Field(foreign_key="user.id")
    train_id: int = Field(foreign_key="train.id")

    passenger_name: str
    age: int
    booking_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    pnr: str = Field(unique=True, index=True)
    status: str = "Confirmed"