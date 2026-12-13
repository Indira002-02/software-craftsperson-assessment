from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: Optional[str] = "user"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    reated_at: Optional[datetime] = None
    id: int
    full_name: str
    email: EmailStr
    role: str
    

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class EventCreate(BaseModel):
    event_code: str
    title: str
    description: Optional[str] = None
    venue: str
    category: str
    date_time: datetime
    total_seats: int
    ticket_price: float
    image_url: Optional[str] = None


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    venue: Optional[str] = None
    category: Optional[str] = None
    date_time: Optional[datetime] = None
    total_seats: Optional[int] = None
    available_seats: Optional[int] = None
    ticket_price: Optional[float] = None
    image_url: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    event_code: str
    title: str
    description: Optional[str] = None
    venue: str
    category: str
    date_time: datetime
    total_seats: int
    available_seats: int
    ticket_price: float
    image_url: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AddSeatsSchema(BaseModel):
    seats: int


class SeatLayoutResponse(BaseModel):
    event_id: int
    total_seats: int
    rows: int
    cols: int
    occupied_seats: List[str]


class BookingCreate(BaseModel):
    tickets: int
    seat_numbers: Optional[List[str]] = None


class BookingResponse(BaseModel):
    id: int
    user_id: int
    event_id: int
    tickets: int
    seat_numbers: Optional[str] = None
    total_price: float
    status: str
    created_at: datetime
    event: Optional[EventResponse] = None

    model_config = ConfigDict(from_attributes=True)