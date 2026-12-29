from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from sqlmodel import Session, select
from pwdlib import PasswordHash
import random
from app.models import Booking
from app.schemas import BookingCreate, BookingRead

from app.database import engine, create_db_and_tables
from app.models import User
from app.schemas import UserCreate, UserRead, UserLogin
from app.security import create_access_token, verify_access_token
from app.models import Train
from app.schemas import TrainCreate, TrainRead
from sqlalchemy import update
import secrets

app = FastAPI(
    title="RailConnect API",
    description="Railway Booking Backend",
    version="1.0.0"
)

password_hash = PasswordHash.recommended()
security = HTTPBearer()
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = verify_access_token(token)
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    with Session(engine) as session:
        user = session.get(User, int(user_id))

        if user is None:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
def home():
    return {
        "message": "Welcome to RailConnect!",
        "status": "Backend is running"
    }


@app.post("/register", response_model=UserRead)
def register_user(user_data: UserCreate):

    with Session(engine) as session:

        # Check if email already exists
        statement = select(User).where(
            User.email == user_data.email
        )
        existing_user = session.exec(statement).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        # Hash the password
        hashed_password = password_hash.hash(user_data.password)

        # Create new user
        new_user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=hashed_password
        )

        # Save user in database
        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return new_user

@app.post("/login")
def login_user(user_data: UserLogin):

    with Session(engine) as session:

        statement = select(User).where(
            User.email == user_data.email
        )

        user = session.exec(statement).first()
        print("USER FOUND:", user is not None)

        if not user or not password_hash.verify(
            user_data.password,
            user.hashed_password
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        token = create_access_token({
            "sub": str(user.id)
        })

        return {
            "access_token": token,
            "token_type": "bearer"
        }

@app.get("/me", response_model=UserRead)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


@app.post("/trains", response_model=TrainRead)
def add_train(
    train_data: TrainCreate,
    current_admin: User = Depends(get_current_admin)
):
    with Session(engine) as session:
        new_train = Train(
            train_number=train_data.train_number,
            train_name=train_data.train_name,
            source=train_data.source,
            destination=train_data.destination,
            total_seats=train_data.total_seats,
            available_seats=train_data.total_seats,
            departure_time=train_data.departure_time,
            arrival_time=train_data.arrival_time
        )

        session.add(new_train)
        session.commit()
        session.refresh(new_train)

        return new_train


@app.put("/trains/{train_id}", response_model=TrainRead)
def update_train(
    train_id: int,
    train_data: TrainCreate,
    current_admin: User = Depends(get_current_admin)
):
    with Session(engine) as session:
        train = session.get(Train, train_id)

        if not train:
            raise HTTPException(
                status_code=404,
                detail="Train not found"
            )

        # Calculate already booked seats
        booked_seats = train.total_seats - train.available_seats

        # New capacity cannot be less than booked seats
        if train_data.total_seats < booked_seats:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot reduce capacity below {booked_seats} booked seats"
            )

        train.train_number = train_data.train_number
        train.train_name = train_data.train_name
        train.source = train_data.source
        train.destination = train_data.destination
        train.total_seats = train_data.total_seats

        # Adjust available seats
        train.available_seats = train_data.total_seats - booked_seats

        train.departure_time = train_data.departure_time
        train.arrival_time = train_data.arrival_time

        session.add(train)
        session.commit()
        session.refresh(train)

        return train


@app.delete("/trains/{train_id}")
def delete_train(
    train_id: int,
    current_admin: User = Depends(get_current_admin)
):
    with Session(engine) as session:
        train = session.get(Train, train_id)

        if not train:
            raise HTTPException(
                status_code=404,
                detail="Train not found"
            )

        # Check whether bookings exist
        statement = select(Booking).where(
            Booking.train_id == train_id
        )
        bookings = session.exec(statement).first()

        if bookings:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete train because booking records exist"
            )

        session.delete(train)
        session.commit()

        return {
            "message": "Train deleted successfully"
        }


@app.get("/trains", response_model=list[TrainRead])
def get_all_trains():

    with Session(engine) as session:
        trains = session.exec(select(Train)).all()
        return trains

@app.get("/trains/search", response_model=list[TrainRead])
def search_trains(source: str, destination: str):

    with Session(engine) as session:
        statement = select(Train).where(
            Train.source == source,
            Train.destination == destination
        )

        trains = session.exec(statement).all()
        return trains



@app.post("/bookings", response_model=BookingRead)
def book_ticket(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user)
):
    with Session(engine) as session:
        try:
            # Check train exists
            train = session.get(Train, booking_data.train_id)

            if not train:
                raise HTTPException(
                    status_code=404,
                    detail="Train not found"
                )

            # Atomically reserve one seat
            statement = (
                update(Train)
                .where(
                    Train.id == booking_data.train_id,
                    Train.available_seats > 0
                )
                .values(
                    available_seats=Train.available_seats - 1
                )
            )

            result = session.execute(statement)

            if result.rowcount == 0:
                raise HTTPException(
                    status_code=400,
                    detail="No seats available"
                )

            # Create booking
            new_booking = Booking(
                user_id=current_user.id,
                train_id=booking_data.train_id,
                passenger_name=booking_data.passenger_name,
                age=booking_data.age,
                pnr=str(secrets.randbelow(9000000000) + 1000000000),
                status="Confirmed"
            )

            session.add(new_booking)
            session.commit()
            session.refresh(new_booking)

            return new_booking

        except Exception:
            session.rollback()
            raise


@app.get("/my-bookings", response_model=list[BookingRead])
def get_my_bookings(
    current_user: User = Depends(get_current_user)
):
    with Session(engine) as session:
        statement = select(Booking).where(
            Booking.user_id == current_user.id
        )

        bookings = session.exec(statement).all()
        return bookings


@app.post("/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user)
):
    with Session(engine) as session:

        booking = session.get(Booking, booking_id)

        if not booking:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        if booking.user_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot cancel another user's booking"
            )

        if booking.status == "Cancelled":
            raise HTTPException(
                status_code=400,
                detail="Booking is already cancelled"
            )

        train = session.get(Train, booking.train_id)

        if not train:
            raise HTTPException(
                status_code=404,
                detail="Train not found"
            )

        booking.status = "Cancelled"
        train.available_seats += 1

        session.add(booking)
        session.add(train)
        session.commit()

        return {
            "message": "Ticket cancelled successfully",
            "pnr": booking.pnr,
            "status": booking.status
        }
