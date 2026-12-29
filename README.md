# RailConnect 🚆

**RailConnect** is a railway reservation backend API built using Python, FastAPI, SQLModel, and SQLite. It allows passengers to register, log in, search for trains, book tickets, receive a unique PNR, view their bookings, and cancel tickets.

Administrators can manage train information, routes, fares, and seat availability through protected APIs.

## Features

### User Accounts
- User registration and login
- JWT-based authentication
- Secure password hashing using Argon2
- User profile management
- Logout with token revocation
- Forgot password and reset password
- Password reset tokens with expiration and single-use validation

### Admin Management
- Admin authentication and authorization
- Add new trains
- Update train details
- Deactivate trains
- Manage train fares and seat availability

### Train Search
- Search trains by source and destination
- Filter trains by journey date
- View departure and arrival timings
- Check ticket fare and available seats
- Exclude inactive trains from search results

### Ticket Booking
- Book tickets for available trains
- Generate unique PNR numbers
- View personal booking history
- Cancel existing bookings
- Restore seats after cancellation
- Prevent repeated cancellation and seat release

### Database
- SQLite database
- SQLModel-based database models
- User, Train, Booking, RevokedToken, and PasswordResetToken tables

## Tech Stack

- Python 3.11+
- FastAPI
- Uvicorn
- SQLModel
- SQLite
- Pydantic
- PyJWT
- pwdlib with Argon2
- Pytest
- HTTPX

## Project Structure

```text
RailConnect/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── tests/
│   └── test_api.py
│
├── screenshots/
│
├── .gitignore
├── requirements.txt
├── README.md
└── .env.example
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shouryashar18/RailConnect.git
cd RailConnect
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Never upload your actual `.env` file or secret keys to GitHub.

### 6. Run the application

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI Swagger documentation:

http://127.0.0.1:8000/docs

### Important API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a user |
| POST | `/login` | User login |
| GET | `/me` | View logged-in user profile |
| POST | `/logout` | Logout and revoke token |
| POST | `/forgot-password` | Request password reset |
| POST | `/reset-password` | Reset password |
| POST | `/trains` | Add a train (Admin) |
| GET | `/trains` | View active trains |
| GET | `/trains/search` | Search trains |
| PUT | `/trains/{train_id}` | Update train (Admin) |
| DELETE | `/trains/{train_id}` | Deactivate train (Admin) |
| POST | `/bookings` | Book a ticket |
| GET | `/my-bookings` | View personal bookings |
| POST | `/bookings/{booking_id}/cancel` | Cancel a booking |

## Running Tests

Run the automated API tests using:

```bash
python -m pytest -v
```

The test suite covers:
- Home endpoint
- User registration
- Successful login
- Invalid login
- Train search
- Unauthorized booking history access
- Ticket booking and cancellation

## Screenshots

### API Documentation
![API Documentation](APIDocumentation.png)

### User Registration
![User Registration](register.png)

### Train Search
![Train Search](trainsearch,png.png)

### Ticket Booking
![Ticket Booking](booking.png)

### My Bookings
![My Bookings](mybookings.png)

### Forgot Password
![Forgot Password](forgotPass.png)

### Reset Password
![Reset Password](ResetPass.png)

## Future Improvements

- Dedicated station and route management
- Automated email delivery for password reset
- Payment status simulation
- More comprehensive automated tests
- Improved concurrency testing for simultaneous bookings

## Author

**Shourya Sharma**

B.Tech Student | Artificial Intelligence

GitHub: [shouryashar18](https://github.com/shouryashar18)

Project Repository: [RailConnect](https://github.com/shouryashar18/RailConnect)
