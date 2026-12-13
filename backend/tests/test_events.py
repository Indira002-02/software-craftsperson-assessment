import pytest
from datetime import datetime, timedelta, timezone

def get_admin_headers(client):
    """Helper to register an admin user and return JWT headers."""
    client.post("/api/auth/register", json={
        "full_name": "Admin User",
        "email": "admin_events@example.com",
        "password": "Password123!",
        "role": "admin"
    })
    res = client.post("/api/auth/login", json={
        "email": "admin_events@example.com",
        "password": "Password123!"
    })
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

class TestEvents:
    def test_create_event_success(self, client):
        headers = get_admin_headers(client)
        future_date = (datetime.now(timezone.utc) + timedelta(days=10)).isoformat()
        
        res = client.post("/api/events", json={
            "event_code": "EVT-101",
            "title": "Tech Conference 2026",
            "description": "Annual tech summit",
            "venue": "Grand Hall",
            "category": "conference",
            "date_time": future_date,
            "total_seats": 100,
            "ticket_price": 50.0
        }, headers=headers)
        
        assert res.status_code == 201
        assert res.json()["event_code"] == "EVT-101"

    def test_get_events_list(self, client):
        headers = get_admin_headers(client)
        res = client.get("/api/events", headers=headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)

    def test_search_events_by_category_and_keyword(self, client):
        headers = get_admin_headers(client)
        res = client.get("/api/events/search?category=conference", headers=headers)
        assert res.status_code == 200
        assert isinstance(res.json(), list)
