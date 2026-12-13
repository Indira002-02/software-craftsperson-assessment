import pytest
from datetime import datetime, timedelta, timezone

def register_and_login(client, email, password="Password123!", role="customer"):
    client.post("/api/auth/register", json={
        "full_name": "Test Account",
        "email": email,
        "password": password,
        "role": role
    })
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

# 1. Test unauthenticated requests return 401
def test_unauthenticated_events_access_returns_401(client):
    res = client.get("/api/events")
    assert res.status_code == 401

# 2. Test customer role receives 403 on all admin routes
def test_customer_role_denied_on_admin_actions(client):
    headers = register_and_login(client, "customer@example.com", role="customer")
    
    future_time = (datetime.now(timezone.utc) + timedelta(days=5)).isoformat()
    
    # Create Event
    res_create = client.post("/api/events", json={
        "event_code": "EVT-CUST-1",
        "title": "Customer Created Event",
        "venue": "Main Hall",
        "category": "conference",
        "date_time": future_time,
        "total_seats": 50,
        "ticket_price": 25.0
    }, headers=headers)
    assert res_create.status_code == 403

    # Update Event
    res_update = client.put("/api/events/1", json={"title": "Updated Title"}, headers=headers)
    assert res_update.status_code == 403

    # Add Seats
    res_seats = client.post("/api/events/1/add-seats", json={"seats": 10}, headers=headers)
    assert res_seats.status_code == 403

    # Delete Event
    res_delete = client.delete("/api/events/1", headers=headers)
    assert res_delete.status_code == 403