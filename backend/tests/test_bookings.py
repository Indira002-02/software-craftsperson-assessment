import pytest
from datetime import datetime, timedelta, timezone

def setup_event_and_user(client):
    client.post("/api/auth/register", json={
        "full_name": "Event Organizer",
        "email": "organizer_booking@example.com",
        "password": "Password123!",
        "role": "admin"
    })
    admin_login = client.post("/api/auth/login", json={
        "email": "organizer_booking@example.com",
        "password": "Password123!"
    })
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    future_date = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    past_date = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()

    evt_res = client.post("/api/events", json={
        "event_code": "EVT-BOOK-1",
        "title": "Music Concert",
        "venue": "Arena 1",
        "category": "concert",
        "date_time": future_date,
        "total_seats": 10,
        "ticket_price": 30.0
    }, headers=admin_headers)
    event_id = evt_res.json()["id"]

    past_evt_res = client.post("/api/events", json={
        "event_code": "EVT-PAST-1",
        "title": "Old Concert",
        "venue": "Arena 2",
        "category": "concert",
        "date_time": past_date,
        "total_seats": 10,
        "ticket_price": 30.0
    }, headers=admin_headers)
    past_event_id = past_evt_res.json()["id"]

    client.post("/api/auth/register", json={
        "full_name": "Customer User",
        "email": "customer_booking@example.com",
        "password": "Password123!",
        "role": "user"
    })
    user_login = client.post("/api/auth/login", json={
        "email": "customer_booking@example.com",
        "password": "Password123!"
    })
    user_headers = {"Authorization": f"Bearer {user_login.json()['access_token']}"}

    return event_id, past_event_id, user_headers

class TestBookings:
    def test_book_tickets_success(self, client):
        event_id, _, user_headers = setup_event_and_user(client)
        res = client.post(f"/api/events/{event_id}/book", json={"tickets": 2}, headers=user_headers)
        assert res.status_code == 201
        assert res.json()["tickets"] == 2

    def test_book_tickets_exceeds_available_seats(self, client):
        event_id, _, user_headers = setup_event_and_user(client)
        res = client.post(f"/api/events/{event_id}/book", json={"tickets": 50}, headers=user_headers)
        assert res.status_code == 400

    def test_book_past_event_fails(self, client):
        _, past_event_id, user_headers = setup_event_and_user(client)
        res = client.post(f"/api/events/{past_event_id}/book", json={"tickets": 1}, headers=user_headers)
        assert res.status_code == 400
