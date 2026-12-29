
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str


class UserRead(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    created_at: datetime


class UserLogin(BaseModel):
    email: EmailStr
    password: str



class TrainCreate(BaseModel):
    train_number: str
    train_name: str
    source: str
    destination: str
    total_seats: int = Field(gt=0)
    departure_time: str
    arrival_time: str
    fare: float = Field(gt=0)
    journey_date: str


class TrainRead(BaseModel):
    id: int
    train_number: str
    train_name: str
    source: str
    destination: str
    total_seats: int
    available_seats: int
    departure_time: str
    arrival_time: str
    fare: float
    journey_date: str
    is_active: bool


class BookingCreate(BaseModel):
    train_id: int = Field(gt=0)
    passenger_name: str = Field(min_length=2)
    age: int = Field(gt=0, le=120)


class BookingRead(BaseModel):
    id: int
    user_id: int
    train_id: int
    passenger_name: str
    age: int
    pnr: str
    status: str
    booking_date: datetime


class UserAdminUpdate(BaseModel):
    is_admin: bool

class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8)