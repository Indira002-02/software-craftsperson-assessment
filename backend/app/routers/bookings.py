from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Booking, BookedSeat, Event, User
from app.schemas import BookingCreate, BookingResponse
from app.security import get_current_user

try:
    from app.services.email import send_booking_confirmation_email
except ImportError:
    def send_booking_confirmation_email(*args, **kwargs):
        pass

router = APIRouter(prefix="/api", tags=["Bookings"])


def _is_event_in_past(event_date_time: datetime) -> bool:
    now_utc = datetime.now(timezone.utc)
    if event_date_time.tzinfo is None:
        event_date_time = event_date_time.replace(tzinfo=timezone.utc)
    return event_date_time < now_utc


@router.post(
    "/events/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def reserve_tickets(
    event_id: int,
    booking_in: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found.")

    if _is_event_in_past(event.date_time):
        raise HTTPException(
            status_code=400, detail="Cannot book tickets for past events."
        )

    if booking_in.tickets < 1:
        raise HTTPException(
            status_code=400, detail="Ticket quantity must be at least 1."
        )

    selected_seats = booking_in.seat_numbers or []
    if selected_seats and len(selected_seats) != booking_in.tickets:
        raise HTTPException(
            status_code=400,
            detail=f"Selected {len(selected_seats)} seats, but requested {booking_in.tickets} tickets.",
        )

    # 1. Atomic SQL update for seat capacity
    stmt = (
        update(Event)
        .where(Event.id == event_id, Event.available_seats >= booking_in.tickets)
        .values(available_seats=Event.available_seats - booking_in.tickets)
    )
    result = db.execute(stmt)

    if result.rowcount == 0:
        raise HTTPException(
            status_code=400,
            detail=f"Only {event.available_seats} seats remaining.",
        )

    total_price = event.ticket_price * booking_in.tickets
    seat_str = ",".join(selected_seats) if selected_seats else None

    # 2. Create booking record
    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        tickets=booking_in.tickets,
        quantity=booking_in.tickets,
        seat_numbers=seat_str,
        total_price=total_price,
        status="confirmed",
    )
    db.add(new_booking)
    db.flush()

    # 3. Race-safe seat reservations via unique constraint
    if selected_seats:
        try:
            for s in selected_seats:
                seat_label = s.strip()
                if seat_label:
                    db.add(
                        BookedSeat(
                            event_id=event_id,
                            booking_id=new_booking.id,
                            seat_label=seat_label,
                        )
                    )
            db.flush()
        except IntegrityError:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail="One or more selected seats are already reserved.",
            )

    db.commit()
    db.refresh(new_booking)

    send_booking_confirmation_email(
        user_email=current_user.email,
        user_name=current_user.full_name,
        event_title=event.title,
        tickets=booking_in.tickets,
        seats=selected_seats,
        total_price=total_price,
        booking_id=new_booking.id,
    )

    return new_booking


@router.get("/bookings/me", response_model=List[BookingResponse])
def get_user_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Booking)
        .filter(Booking.user_id == current_user.id)
        .order_by(Booking.created_at.desc())
        .all()
    )


@router.get("/admin/bookings")
def get_all_bookings_admin(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")

    bookings = db.query(Booking).order_by(Booking.created_at.desc()).all()
    result = []
    for b in bookings:
        name = b.user.full_name if b.user else None
        email = b.user.email if b.user else None
        title = b.event.title if b.event else None
        result.append(
            {
                "id": b.id,
                "booking_id": b.id,
                "user_id": b.user_id,
                "event_id": b.event_id,
                "tickets": b.tickets,
                "quantity": b.tickets,
                "seat_numbers": b.seat_numbers,
                "total_price": b.total_price,
                "status": b.status,
                "created_at": b.created_at,
                # customer fields (several common names)
                "customer_name": name,
                "user_name": name,
                "full_name": name,
                "email": email,
                "user_email": email,
                "customer_email": email,
                # event fields
                "event_title": title,
                "event_name": title,
                "title": title,
                "event": {"id": b.event_id, "title": title},
                "user": {"id": b.user_id, "full_name": name, "email": email},
            }
        )
    return result


@router.post("/bookings/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = (
        db.query(Booking)
        .filter(Booking.id == booking_id, Booking.user_id == current_user.id)
        .first()
    )
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found.")

    event = db.query(Event).filter(Event.id == booking.event_id).first()
    if event and _is_event_in_past(event.date_time):
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel booking for a past event.",
        )

    cancel_stmt = (
        update(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == current_user.id,
            Booking.status == "confirmed",
        )
        .values(status="cancelled")
    )
    cancel_result = db.execute(cancel_stmt)

    if cancel_result.rowcount == 0:
        raise HTTPException(
            status_code=400, detail="Booking is already cancelled."
        )

    # Free reserved seats
    db.query(BookedSeat).filter(BookedSeat.booking_id == booking_id).delete()

    # Restore capacity
    if event:
        db.execute(
            update(Event)
            .where(Event.id == booking.event_id)
            .values(available_seats=Event.available_seats + booking.tickets)
        )

    db.commit()
    db.refresh(booking)
    return booking