from datetime import date, datetime, time, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import DBEvent  # use the class name in your models.py
from app.schemas import EventResponse
from app.security import get_current_user, require_admin

router = APIRouter(prefix="/api/events", tags=["Events"],
                   dependencies=[Depends(get_current_user)])


def upcoming_events(db: Session):
    """Query for events that haven't started (dates are stored as UTC)."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return db.query(DBEvent).filter(DBEvent.date_time > now)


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