import os
import tempfile
import threading
import pytest
from datetime import datetime, timedelta, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db
from app.security import hash_password
from app.models import User, Event


def test_concurrent_seat_reservations_real_db():
    # 1. Create a real temporary database file
    db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    db_file.close()
    db_url = f"sqlite:///{db_file.name}"

    engine = create_engine(db_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)

    try:
        # 2. Setup Admin and 5-seat Event
        db = TestingSessionLocal()
        admin = User(
            full_name="Admin",
            email="admin_conc@example.com",
            hashed_password=hash_password("Pass123!"),
            role="admin",
        )
        db.add(admin)
        db.commit()

        future_date = datetime.now(timezone.utc) + timedelta(days=2)
        evt = Event(
            event_code="EVT-CONC-50",
            title="High Demand Concert",
            venue="Arena",
            category="music",
            date_time=future_date,
            total_seats=5,
            available_seats=5,
            ticket_price=100.0,
        )
        db.add(evt)
        db.commit()
        event_id = evt.id
        db.close()

        # 3. Create 50 user tokens
        users_headers = []
        for i in range(50):
            email = f"user_{i}@example.com"
            client.post(
                "/api/auth/register",
                json={
                    "full_name": f"User {i}",
                    "email": email,
                    "password": "Password123!",
                    "role": "user",
                },
            )
            login_res = client.post(
                "/api/auth/login", json={"email": email, "password": "Password123!"}
            )
            token = login_res.json()["access_token"]
            users_headers.append({"Authorization": f"Bearer {token}"})

        # 4. Multi-Threaded Attack: 50 threads book 1 ticket simultaneously
        results = []

        def book_ticket(headers):
            res = client.post(
                f"/api/events/{event_id}/book",
                json={"tickets": 1},
                headers=headers,
            )
            results.append(res.status_code)

        threads = [threading.Thread(target=book_ticket, args=(h,)) for h in users_headers]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # 5. Assertions
        successes = results.count(201)
        failures = results.count(400)

        db = TestingSessionLocal()
        final_event = db.query(Event).filter(Event.id == event_id).first()
        remaining = final_event.available_seats
        db.close()

        assert (
            successes == 5
        ), f"Expected exactly 5 successful bookings, got {successes}"
        assert (
            failures == 45
        ), f"Expected exactly 45 rejected bookings, got {failures}"
        assert remaining == 0, f"Expected 0 remaining seats, got {remaining}"

    finally:
        # Dispose connection pool to release Windows file locks before unlinking
        app.dependency_overrides.clear()
        engine.dispose()
        try:
            os.unlink(db_file.name)
        except OSError:
            pass
