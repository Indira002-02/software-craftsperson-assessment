from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Text, UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")  # 'user' or 'admin'

    bookings = relationship("Booking", back_populates="user")


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=False)  # music, conference, theater, food, comedy, sports
    venue = Column(String, nullable=False)
    date_time = Column(DateTime, default=datetime.utcnow)
    ticket_price = Column(Float, nullable=False, default=0.0)
    total_seats = Column(Integer, nullable=False, default=100)
    available_seats = Column(Integer, nullable=False, default=100)
    image_url = Column(String, nullable=True)
    event_code = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    bookings = relationship("Booking", back_populates="event")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    tickets = Column(Integer, nullable=False, default=1)
    quantity = Column(Integer, nullable=False, default=1)
    seat_numbers = Column(Text, nullable=True)  # e.g. "A1,A2,A3"
    total_price = Column(Float, nullable=False, default=0.0)
    status = Column(String, default="confirmed")  # 'confirmed' or 'cancelled'
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
    booked_seats = relationship(
        "BookedSeat", back_populates="booking", cascade="all, delete-orphan"
    )


class BookedSeat(Base):
    __tablename__ = "booked_seats"
    __table_args__ = (
        UniqueConstraint("event_id", "seat_label", name="uq_event_seat"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    seat_label = Column(String, nullable=False)

    booking = relationship("Booking", back_populates="booked_seats")


# Aliases to guarantee compatibility across all router imports
DBUser = User
DBEvent = Event
DBBooking = Booking
DBBookedSeat = BookedSeat