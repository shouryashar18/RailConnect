# RailConnect 🚆

**RailConnect** is a Railway Reservation Backend API developed using Python, FastAPI, SQLModel, and SQLite. It provides essential railway booking functionalities, including user authentication, train management, train searching, ticket booking, PNR generation, and booking cancellation.

## Features

- User Registration and Login
- JWT-based Authentication
- Secure Password Hashing
- Admin Authentication and Authorization
- Add, Update, and Delete Trains
- Search Trains by Source and Destination
- Book Train Tickets
- Automatic PNR Generation
- Seat Availability Management
- Cancel Bookings and Restore Seats
- Input Validation
- SQLite Database Integration
- Interactive API Documentation using Swagger UI

## Tech Stack

- **Language:** Python
- **Framework:** FastAPI
- **ORM:** SQLModel
- **Database:** SQLite
- **Authentication:** JWT
- **Validation:** Pydantic
- **Password Hashing:** Argon2
- **Server:** Uvicorn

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
├── .venv/
├── .env
├── railconnect.db
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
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
pip install fastapi uvicorn sqlmodel "pwdlib[argon2]" email-validator PyJWT python-dotenv
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use a secure secret key. Never upload your actual `.env` file to GitHub.

### 6. Run the Application

```bash
python -m uvicorn app.main:app --reload
```

## API Documentation

Once the application is running, access the following URLs:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | User login and token generation |
| GET | `/me` | Get current user details |
| POST | `/trains` | Add a train (Admin) |
| GET | `/trains` | Get all trains |
| GET | `/trains/search` | Search available trains |
| PUT | `/trains/{train_id}` | Update train details (Admin) |
| DELETE | `/trains/{train_id}` | Delete a train (Admin) |
| POST | `/bookings` | Book a train ticket |
| GET | `/my-bookings` | View personal bookings |
| POST | `/bookings/{booking_id}/cancel` | Cancel a booking |

## Database Models

The application uses three main database models:

- **User:** Stores user details, email, and authentication information.
- **Train:** Stores train numbers, names, routes, and seat availability.
- **Booking:** Stores passenger information, booking details, PNR, and booking status.

## Security

- Passwords are stored using secure hashing.
- JWT-based authentication protects user-specific routes.
- Admin authorization restricts administrative operations.
- Pydantic validation checks incoming request data.
- Database transactions help maintain booking and seat consistency.

## Future Improvements

- Frontend Integration
- Payment Gateway Integration
- Email and SMS Booking Notifications
- Automated Testing
- Cloud Deployment

## Screenshots

### 1. API Documentation
![API Documentation](screenshots/APIDocumentation.png)

### 2. User Registration
![User Registration](screenshots/register.png)

### 3. Train Search
![Train Search](screenshots/trainsearch,png.png)

### 4. Ticket Booking
![Ticket Booking](screenshots/booking.png)

### 5. My Bookings
![My Bookings](screenshots/mybookings.png)

## Author

**Shourya Sharma**

B.Tech – Artificial Intelligence

GitHub: https://github.com/shouryashar18
