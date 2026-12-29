# RailConnect 🚆

**RailConnect** is a Railway Reservation Backend API built using Python, FastAPI, SQLModel, and SQLite. It provides a structured backend for railway reservations, including user authentication, train management, train search, ticket booking, PNR generation, and booking cancellation.

## Features

### User Authentication
- User Registration and Login
- JWT-based Authentication
- Secure Password Hashing using Argon2
- User Profile Management
- Logout with Token Revocation
- Forgot Password and Reset Password
- Protected User-specific Routes

### Train Management (Admin)
- Add New Trains
- Update Train Details
- Deactivate Trains
- Manage Train Routes and Timings
- Set Train Fare and Seat Capacity
- Admin Authentication and Authorization

### Train Search
- Search Trains by Source and Destination
- Filter Trains by Journey Date
- View Departure and Arrival Timings
- Check Ticket Fare
- View Available Seats
- Exclude Inactive Trains from Search

### Ticket Booking
- Book Train Tickets
- Automatic PNR Generation
- View Personal Booking History
- Cancel Existing Bookings
- Automatic Seat Availability Updates
- Prevent Repeated Booking Cancellation
- Validate Train and Seat Availability

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Programming Language |
| FastAPI | Backend Framework |
| SQLModel | ORM and Database Models |
| SQLite | Database |
| Pydantic | Data Validation |
| PyJWT | JWT Authentication |
| pwdlib (Argon2) | Password Hashing |
| Uvicorn | ASGI Server |

## Project Structure

```text
RailConnect/
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── .gitignore
├── requirements.txt
├── .env
├── railconnect.db
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/shouryashar18/RailConnect.git
cd RailConnect
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

For Windows:

```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use a secure secret key and never upload your actual `.env` file to GitHub.

### 6. Run the Application

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

Once the application is running, access:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | User login and token generation |
| GET | `/me