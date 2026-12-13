from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, events, bookings  # also loads the models

# Create any missing tables (doesn't alter existing ones)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ticket Booking API")

# Only allow the local React app. Add your deployed URL later.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Event Ticket Booking API is operational"}