
from datetime import datetime, timedelta, timezone
import secrets

import jwt
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pwdlib import PasswordHash
from sqlalchemy import update
from sqlmodel import Session, select

from app.database import engine, create_db_and_tables
from app.models import User, Train, Booking, RevokedToken, PasswordResetToken
from app.schemas import (
    UserCreate, UserRead, UserLogin,
    TrainCreate, TrainRead,
    BookingCreate, BookingRead,
    ForgotPasswordRequest, ResetPasswordRequest
)
from app.security import create_access_token, verify_access_token


app = FastAPI(
    title="RailConnect API",
    description="Railway Booking Backend",
    version="1.0.0"
)

password_hash = PasswordHash.recommended()
security = HTTPBearer()


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
def home():
    return {
        "message": "Welcome to RailConnect!",
        "status": "Backend is running"
    }


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = verify_access_token(token)
        user_id = payload.get("sub")
        token_id = payload.get("jti")

        if user_id is None or token_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")

    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    with Session(engine) as session:
        revoked = session.exec(
            select(RevokedToken).where(
                RevokedToken.jti == token_id
            )
        ).first()

        if revoked:
            raise HTTPException(
                status_code=401,
                detail="Token has been revoked. Please login again."
            )

        user = session.get(User, int(user_id))

        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        return user


def get_current_admin(
    current_user: User = Depends(get_current_user)
):
    if not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


@app.post("/register", response_model=UserRead)
def register_user(user_data: UserCreate):
    with Session(engine) as session:
        existing_user = session.exec(
            select(User).where(User.email == user_data.email)
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        new_user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            hashed_password=password_hash.hash(user_data.password)
        )

        session.add(new_user)
        session.commit()
        session.refresh(new_user)

        return new_user


@app.post("/login")
def login_user(user_data: UserLogin):
    with Session(engine) as session:
        user = session.exec(
            select(User).where(User.email == user_data.email)
        ).first()

        if not user or not password_hash.verify(
            user_data.password,
            user.hashed_password
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        token = create_access_token({"sub": str(user.id)})

        return {
            "access_token": token,
            "token_type": "bearer"
        }


@app.get("/me", response_model=UserRead)
def read_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user


@app.post("/logout")
def logout_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user)
):
    payload = verify_access_token(credentials.credentials)
    token_id = payload["jti"]

    with Session(engine) as session:
        existing = session.exec(
            select(RevokedToken).where(
                RevokedToken.jti == token_id
            )
        ).first()

        if not existing:
            session.add(RevokedToken(jti=token_id))
            session.commit()

    return {"message": "Logout successful"}


@app.post("/forgot-password")
def forgot_password(request: ForgotPasswordRequest):
    with Session(engine) as session:
        user = session.exec(
            select(User).where(User.email == request.email)
        ).first()

        if not user:
            return {
                "message": "If the account exists, a reset token has been generated."
            }

        reset_token = secrets.token_urlsafe(32)

        reset_record = PasswordResetToken(
            user_id=user.id,
            token=reset_token,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15)
        )

        session.add(reset_record)
        session.commit()

        return {
            "message": "Password reset token generated. Valid for 15 minutes.",
            "development_reset_token": reset_token
        }


@app.post("/reset-password")
def reset_password(request: ResetPasswordRequest):
    with Session(engine) as session:
        reset_record = session.exec(
            select(PasswordResetToken).where(
                PasswordResetToken.token == request.token
            )
        ).first()

        if not reset_record or reset_record.used:
            raise HTTPException(
                status_code=400,
                detail="Invalid or already used reset token"
            )

        expiry = reset_record.expires_at

        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)

        if expiry <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail="Reset token has expired"
            )

        user = session.get(User, reset_record.user_id)

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        user.hashed_password = password_hash.hash(request.new_password)
        reset_record.used = True

        session.add(user)
        session.add(reset_record)
        session.commit()

        return {"message": "Password reset successful. Please login again."}


@app.post("/trains", response_model=TrainRead)
def add_train(
    train_data: TrainCreate,
    current_admin: User = Depends(get_current_admin)
):
    with Session(engine) as session:
        existing_train = session.exec(
            select(Train).where(
                Train.train_number == train_data.train_number
            )
        ).first()

        if existing_train:
            raise HTTPException(
                status_code=400,
                detail="Train number already exists"
            )

        new_train = Train(
            train_number=train_data.train_number,
            train_name=train_data.train_name,
            source=train_data.source,
            destination=train_data.destination,
            total_seats=train_data.total_seats,
            available_seats=train_data.total_seats,
            departure_time=train_data.departure_time,
            arrival_time=train_data.arrival_time,
            fare=train_data.fare,
            journey_date=train_data.journey_date,
            is_active=True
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
            raise HTTPException(status_code=404, detail="Train not found")

        booked_seats = train.total_seats - train.available_seats

        if train_data.total_seats < booked_seats:
            raise HTTPException(
                status_code=400,
                detail="Cannot reduce capacity below booked seats"
            )

        duplicate = session.exec(
            select(Train).where(
                Train.train_number == train_data.train_number,
                Train.id != train_id
            )
        ).first()

        if duplicate:
            raise HTTPException(
                status_code=400,
                detail="Train number already exists"
            )

        train.train_number = train_data.train_number
        train.train_name = train_data.train_name
        train.source = train_data.source
        train.destination = train_data.destination
        train.total_seats = train_data.total_seats
        train.available_seats = train_data.total_seats - booked_seats
        train.departure_time = train_data.departure_time
        train.arrival_time = train_data.arrival_time
        train.fare = train_data.fare
        train.journey_date = train_data.journey_date

        session.add(train)
        session.commit()
        session.refresh(train)

        return train


@app.delete("/trains/{train_id}")
def deactivate_train(
    train_id: int,
    current_admin: User = Depends(get_current_admin)
):
    with Session(engine) as session:
        train = session.get(Train, train_id)

        if not train:
            raise HTTPException(status_code=404, detail="Train not found")

        train.is_active = False
        session.add(train)
        session.commit()

        return {"message": "Train deactivated successfully"}


@app.get("/trains", response_model=list[TrainRead])
def get_all_trains():
    with Session(engine) as session:
        statement = select(Train).where(Train.is_active == True)
        return session.exec(statement).all()


@app.get("/trains/search", response_model=list[TrainRead])
def search_trains(
    source: str,
    destination: str,
    journey_date: str
):
    with Session(engine) as session:
        statement = select(Train).where(
            Train.source == source,
            Train.destination == destination,
            Train.journey_date == journey_date,
            Train.is_active == True
        )

        return session.exec(statement).all()


@app.post("/bookings", response_model=BookingRead)
def book_ticket(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user)
):
    with Session(engine) as session:
        try:
            train = session.get(Train, booking_data.train_id)

            if not train:
                raise HTTPException(
                    status_code=404,
                    detail="Train not found"
                )

            if not train.is_active:
                raise HTTPException(
                    status_code=400,
                    detail="This train is currently inactive"
                )

            statement = (
                update(Train)
                .where(
                    Train.id == booking_data.train_id,
                    Train.available_seats > 0,
                    Train.is_active == True
                )
                .values(
                    available_seats=Train.available_seats - 1
                )
            )

            result = session.execute(statement)

            if result.rowcount == 0:
                raise HTTPException(
                    status_code=400,
                    detail="No seats available or train inactive"
                )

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

        return session.exec(statement).all()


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
