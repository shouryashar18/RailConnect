
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_register():
    response = client.post(
        "/register",
        json={
            "full_name": "Test Passenger",
            "email": "testpassenger@example.com",
            "password": "TestPass123"
        }
    )

    assert response.status_code in [200, 201, 400]


def test_login():
    response = client.post(
        "/login",
        json={
            "email": "testpassenger@example.com",
            "password": "TestPass123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_invalid_login():
    response = client.post(
        "/login",
        json={
            "email": "testpassenger@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401



def test_train_search():
    response = client.get(
        "/trains/search",
        params={
            "source": "New Delhi",
            "destination": "Mumbai Central",
            "journey_date": "2027-01-15"
        }
    )

    assert response.status_code == 200


def test_my_bookings_without_login():
    response = client.get("/my-bookings")

    assert response.status_code in [401, 403]


def test_booking_and_cancellation():
    login_response = client.post(
        "/login",
        json={
            "email": "testpassenger@example.com",
            "password": "TestPass123"
        }
    )

    token = login_response.json()["access_token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    train_response = client.get(
        "/trains/search",
        params={
            "source": "New Delhi",
            "destination": "Mumbai Central",
            "journey_date": "2027-01-15"
        }
    )

    assert train_response.status_code == 200
    trains = train_response.json()
    assert len(trains) > 0

    train_id = trains[0]["id"]

    booking_response = client.post(
        "/bookings",
        headers=headers,
        json={
            "train_id": train_id,
            "passenger_name": "Test Passenger",
            "age": 22
        }
    )

    assert booking_response.status_code == 200

    booking = booking_response.json()
    assert booking["pnr"]

    booking_id = booking["id"]

    cancel_response = client.post(
        f"/bookings/{booking_id}/cancel",
        headers=headers
    )

    assert cancel_response.status_code == 200
