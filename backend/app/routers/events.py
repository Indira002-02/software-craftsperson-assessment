from datetime import date, datetime, time, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DBBooking, DBEvent, User
from app.schemas import AddSeatsSchema, EventCreate, EventResponse, EventUpdate
from app.security import get_current_user

router = APIRouter(
    prefix="/api/events",
    tags=["Events"],
    dependencies=[Depends(get_current_user)],
)


def admin_only(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required.")
    return current_user


def to_naive_utc(value: datetime) -> datetime:
    """Store all datetimes as naive UTC so they compare consistently."""
    if value.tzinfo is not None:
        value = value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


def upcoming_events(db: Session):
    """Query for events that haven't started (dates are stored as UTC)."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return db.query(DBEvent).filter(DBEvent.date_time > now)


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_in: EventCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(admin_only),
):
    if event_in.total_seats < 1:
        raise HTTPException(400, "Total seats must be at least 1.")
    if event_in.ticket_price < 0:
        raise HTTPException(400, "Ticket price cannot be negative.")

    if db.query(DBEvent).filter(DBEvent.event_code == event_in.event_code).first():
        raise HTTPException(400, "An event with this code already exists.")

    event = DBEvent(
        event_code=event_in.event_code,
        title=event_in.title,
        description=event_in.description,
        venue=event_in.venue,
        category=event_in.category,
        date_time=to_naive_utc(event_in.date_time),
        total_seats=event_in.total_seats,
        available_seats=event_in.total_seats,
        ticket_price=event_in.ticket_price,
        image_url=event_in.image_url,
    )
    db.add(event)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "An event with this code already exists.")
    db.refresh(event)
    return event


@router.get("", response_model=List[EventResponse])
def get_all_events(db: Session = Depends(get_db)):
    return upcoming_events(db).order_by(DBEvent.date_time).all()


@router.get("/search", response_model=List[EventResponse])
def search_events(
    category: Optional[str] = None,
    name: Optional[str] = Query(None, alias="q"),
    venue: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    db: Session = Depends(get_db),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(400, "Minimum price cannot exceed maximum price")
    if date_from and date_to and date_from > date_to:
        raise HTTPException(400, "Start date cannot be after end date")

    query = upcoming_events(db)
    if category and category.lower() != "all":
        query = query.filter(func.lower(DBEvent.category) == category.lower())
    if name:
        query = query.filter(DBEvent.title.icontains(name, autoescape=True))
    if venue:
        query = query.filter(DBEvent.venue.icontains(venue, autoescape=True))
    if min_price is not None:
        query = query.filter(DBEvent.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(DBEvent.ticket_price <= max_price)
    if date_from:
        query = query.filter(DBEvent.date_time >= datetime.combine(date_from, time.min))
    if date_to:
        query = query.filter(DBEvent.date_time <= datetime.combine(date_to, time.max))
    return query.order_by(DBEvent.date_time).all()


@router.get("/{event_id}", response_model=EventResponse)
def get_event_by_id(event_id: int, db: Session = Depends(get_db)):
    event = db.query(DBEvent).filter(DBEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")
    return event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    event_in: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(admin_only),
):
    event = db.query(DBEvent).filter(DBEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")

    changes = event_in.model_dump(exclude_unset=True)

    if "ticket_price" in changes and changes["ticket_price"] is not None:
        if changes["ticket_price"] < 0:
            raise HTTPException(400, "Ticket price cannot be negative.")

    # Changing total seats shifts available seats by the same amount
    if changes.get("total_seats") is not None:
        new_total = changes["total_seats"]
        booked = event.total_seats - event.available_seats
        if new_total < booked:
            raise HTTPException(
                400, f"Cannot reduce total seats below the {booked} already booked."
            )
        event.total_seats = new_total
        event.available_seats = new_total - booked

    for field in ("title", "description", "venue", "category", "ticket_price", "image_url"):
        if field in changes and changes[field] is not None:
            setattr(event, field, changes[field])

    if changes.get("date_time") is not None:
        event.date_time = to_naive_utc(changes["date_time"])

    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(admin_only),
):
    event = db.query(DBEvent).filter(DBEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")

    if db.query(DBBooking).filter(DBBooking.event_id == event_id).first():
        raise HTTPException(400, "Cannot delete an event that has bookings.")

    db.delete(event)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats_to_event(
    event_id: int,
    payload: AddSeatsSchema,
    db: Session = Depends(get_db),
    _admin: User = Depends(admin_only),
):
    if payload.seats < 1:
        raise HTTPException(400, "Seats to add must be at least 1.")

    event = db.query(DBEvent).filter(DBEvent.id == event_id).first()
    if not event:
        raise HTTPException(404, "Event not found")

    event.total_seats += payload.seats
    event.available_seats += payload.seats
    db.commit()
    db.refresh(event)
    return event