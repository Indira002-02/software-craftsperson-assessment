import sys
import os
from datetime import datetime, timedelta, timezone

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app import models  # Ensures models are imported before create_all
from app.models import User, Event
from app.security import hash_password


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Seed Admin Account
        admin_email = "admin@example.com"
        if not db.query(User).filter(User.email == admin_email).first():
            admin_user = User(
                full_name="System Administrator",
                email=admin_email,
                hashed_password=hash_password("Admin123!"),
                role="admin",
            )
            db.add(admin_user)
            print("✅ Admin account created: admin@example.com / Admin123!")

        # 2. Seed 6 Category Events with Future Dates and Images
        now = datetime.now(timezone.utc)
        sample_events = [
            {
                "event_code": "MUS-2026-01",
                "title": "Neon Lights Cyberpunk EDM Festival",
                "description": "An immersive night of synthwave, electro, and futuristic laser projection art.",
                "venue": "Cyber Arena Main Stage",
                "category": "music",
                "date_time": now + timedelta(days=5, hours=4),
                "total_seats": 150,
                "available_seats": 150,
                "ticket_price": 85.0,
                "image_url": "https://images.unsplash.com/photo-1470225620780-dba8ba36b745?auto=format&fit=crop&w=800&q=80",
            },
            {
                "event_code": "TECH-2026-02",
                "title": "Global AI & Quantum Summit 2026",
                "description": "Keynotes from industry leaders on autonomous agents, robotics, and next-gen AI.",
                "venue": "Metropolitan Convention Center",
                "category": "conference",
                "date_time": now + timedelta(days=12, hours=2),
                "total_seats": 200,
                "available_seats": 200,
                "ticket_price": 199.99,
                "image_url": "https://images.unsplash.com/photo-1505373877841-8d25f7d46678?auto=format&fit=crop&w=800&q=80",
            },
            {
                "event_code": "THE-2026-03",
                "title": "Broadway Musical: Phantom of the Symphony",
                "description": "An theatrical performance featuring a 50-piece live orchestra and dramatic stage effects.",
                "venue": "Royal Opera House",
                "category": "theater",
                "date_time": now + timedelta(days=15, hours=5),
                "total_seats": 80,
                "available_seats": 80,
                "ticket_price": 95.0,
                "image_url": "https://images.unsplash.com/photo-1507676184212-d03ab07a01bf?auto=format&fit=crop&w=800&q=80",
            },
            {
                "event_code": "FOOD-2026-04",
                "title": "Parrish Art & Gourmet Food Expo",
                "description": "Exquisite culinary creations and fine wine tastings paired with contemporary art exhibits.",
                "venue": "Parrish Exhibition Pavilion",
                "category": "food",
                "date_time": now + timedelta(days=20, hours=1),
                "total_seats": 120,
                "available_seats": 120,
                "ticket_price": 65.0,
                "image_url": "https://parrishart.org/wp-content/uploads/2023/10/GJM2675-small-1400x933.jpg",
            },
            {
                "event_code": "COM-2026-05",
                "title": "Stand-Up Comedy Night: Live Special",
                "description": "Top international comedians performing 2 hours of non-stop hilarious stand-up comedy.",
                "venue": "The Comedy Club Arena",
                "category": "comedy",
                "date_time": now + timedelta(days=3, hours=3),
                "total_seats": 60,
                "available_seats": 60,
                "ticket_price": 35.0,
                "image_url": "https://cdn.district.in/events/cd-media/image/upload/v1773060826/knxnnhw6cniwbaygsfrf.jpg",
            },
            {
                "event_code": "SPO-2026-06",
                "title": "Beach Sports & Tennis Championship",
                "description": "Live tournament featuring top professional athletes competing in beach tennis and football.",
                "venue": "Sunken Beach Sports Court",
                "category": "sports",
                "date_time": now + timedelta(days=8, hours=6),
                "total_seats": 100,
                "available_seats": 100,
                "ticket_price": 45.0,
                "image_url": "https://www.shutterstock.com/image-photo/beach-court-sports-tennis-football-260nw-2581571803.jpg",
            },
        ]

        for evt_data in sample_events:
            existing_evt = (
                db.query(Event)
                .filter(Event.event_code == evt_data["event_code"])
                .first()
            )
            if not existing_evt:
                new_evt = Event(**evt_data)
                db.add(new_evt)
                print(f"🎉 Seeded Event: {evt_data['title']} ({evt_data['category']})")

        db.commit()
        print("✨ Database successfully seeded with 6 future category events!")

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
