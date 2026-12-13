import pytest
from datetime import datetime, timedelta, timezone

def setup_admin_and_booking(client):
    client.post("/api/auth/register", json={
        "full_name": "Admin Lead",
        "email": "admin_cancel@example.com",
        "password": "Password123!",
        "role": "admin"
    })
    admin_login = client.post("/api/auth/login", json={
        "email": "admin_cancel@example.com",
        "password": "Password123!"
    })
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    future_date = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()

    evt_res = client.post("/api/events", json={
        "event_code": "EVT-CANCEL-1",
        "title": "Theater Show",
        "venue": "Stage A",
        "category": "theater",
        "date_time": future_date,
        "total_seats": 20,
        "ticket_price": 40.0
    }, headers=admin_headers)
    event_id = evt_res.json()["id"]

    client.post("/api/auth/register", json={
        "full_name": "Ticket Holder",
        "email": "holder@example.com",
        "password": "Password123!",
        "role": "user"
    })
    user_login = client.post("/api/auth/login", json={
        "email": "holder@example.com",
        "password": "Password123!"
    })
    user_headers = {"Authorization": f"Bearer {user_login.json()['access_token']}"}

    booking_res = client.post(f"/api/events/{event_id}/book", json={"tickets": 3}, headers=user_headers)
    booking_id = booking_res.json()["id"]

    return event_id, booking_id, admin_headers, user_headers

class TestAdminAndCancel:
    def test_add_seats_to_event(self, client):
        event_id, _, admin_headers, _ = setup_admin_and_booking(client)
        res = client.post(f"/api/events/{event_id}/add-seats", json={"seats": 10}, headers=admin_headers)
        assert res.status_code == 200
        assert res.json()["total_seats"] == 30

    def test_cancel_booking_restores_seats(self, client):
        _, booking_id, _, user_headers = setup_admin_and_booking(client)
        res = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
        assert res.status_code == 200
        assert res.json()["status"] == "cancelled"

    def test_double_cancellation_fails(self, client):
        _, booking_id, _, user_headers = setup_admin_and_booking(client)
        client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
        res = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
        assert res.status_code == 400
