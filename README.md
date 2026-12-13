# EventTix: Event Ticket Booking System

A full-stack web application for discovering events and booking tickets, with an admin panel that shows every customer reservation.

| | |
|---|---|
| **Repository** | https://github.com/Indira002-02/software-craftsperson-assessment |
| **Demo video** | https://drive.google.com/file/d/1ZX0FCATGJY6XYfM_bg406G4Vj3ym-1HP/view?usp=sharing |
| **Live deployment** | Not deployed (runs locally; see setup below) |

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Tech Stack](#tech-stack)
4. [Project Structure](#project-structure)
5. [Getting Started](#getting-started)
6. [API Reference](#api-reference)
7. [Design Decisions](#design-decisions)
8. [Screenshots](#screenshots)
9. [Testing](#testing)
10. [My AI Usage](#my-ai-usage)
11. [Known Limitations and Future Improvements](#known-limitations-and-future-improvements)

---

## Overview

EventTix lets users browse upcoming events across categories (music, conference, theatre, food, comedy, sports), filter them, and book tickets after signing in. Users can review their own bookings. An administrator has a dedicated panel listing all reservations made by all customers, with customer name, email, event, ticket count, amount paid and status.

The main engineering focus is **correctness under concurrent bookings**. Seat capacity and seat reservations are enforced at the database level, so two simultaneous requests cannot oversell an event or reserve the same seat twice.

## Features

**For users**
- Register with full name, email and password, then sign in
- Browse upcoming events as cards showing category, image and title
- Filter by event name, venue, minimum and maximum price, and a from/to date range
- Filter quickly by category (All Events, Concert, Conference, Theatre, Sports)
- Open an event to see venue, date and time, available seats and ticket price
- Choose the number of tickets and confirm the booking, with an on-screen success message and a live seat count
- View personal bookings under "My Bookings"

**For administrators**
- An "Admin Panel" button appears in the navigation for admin accounts only
- "Customer Ticket Reservations" table: booking ID, customer name, email, event, tickets, total paid, status

**Business rules enforced by the API**
- Bookings for past events are rejected
- Ticket quantity must be at least 1; if specific seat labels are sent, their count must match the ticket quantity
- A booking cannot exceed the seats remaining
- A seat label can only be reserved once per event
- Cancelling a booking releases its seats and restores event capacity; a booking cannot be cancelled twice, and past events cannot be cancelled
- The admin endpoint returns `403` for non-admin users

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy, Uvicorn |
| Database | SQLite (development) |
| Frontend | React, Vite, Tailwind CSS |
| Authentication | Hashed passwords and token-based auth (`app/security.py`) |

## Project Structure

```
event-ticket-booking/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app and router registration
│   │   ├── database.py        # Engine, session and Base
│   │   ├── models.py          # User, Event, Booking, BookedSeat
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── security.py        # Password hashing and authentication
│   │   └── routers/
│   │       └── bookings.py    # Booking, cancellation, admin listing
│   ├── seed_data.py           # Creates the admin account and sample events
│   └── requirements.txt
├── frontend/                  # React + Tailwind client
├── docs/screenshots/          # Screenshots used in this README
├── prompts/                   # Raw AI chat history (see "My AI Usage")
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11 or newer
- Node.js 18 or newer and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Indira002-02/software-craftsperson-assessment.git
cd software-craftsperson-assessment
```

### 2. Backend setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
```

Seed the database with the admin account and six sample events:

```powershell
python seed_data.py
```

Start the API:

```powershell
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Interactive API docs (Swagger UI): http://localhost:8000/docs

If PowerShell blocks the activation script, run this once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 3. Frontend setup

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The app opens at **http://localhost:5173** and talks to the API at `http://localhost:8000`.

### Default admin account (local development only)

| Field | Value |
|---|---|
| Email | `admin@example.com` |
| Password | `Admin123!` |

### Resetting the database

If the schema changes, stop the server and recreate the database:

```powershell
cd backend
Get-ChildItem -Path . -Filter *.db | Remove-Item -Force
python seed_data.py
```

## API Reference

All routes are prefixed with `/api`. Full interactive documentation is at `/docs`.

| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/api/events/{event_id}/book` | Signed-in user | Book tickets, optionally with seat labels |
| GET | `/api/bookings/me` | Signed-in user | List the current user's bookings |
| POST | `/api/bookings/{booking_id}/cancel` | Booking owner | Cancel a booking and release its seats |
| GET | `/api/admin/bookings` | Admin only | List all bookings with customer and event details |
| GET | `/api/events` | Signed-in user | List upcoming events |
| GET | `/api/events/search` | Signed-in user | Filter by category, name (`q`), venue, price range and date range |
| GET | `/api/events/{event_id}` | Signed-in user | Get one event |
| POST | `/api/events` | Admin only | Create an event |
| PUT | `/api/events/{event_id}` | Admin only | Update an event |
| DELETE | `/api/events/{event_id}` | Admin only | Delete an event (rejected if it has bookings) |
| POST | `/api/events/{event_id}/add-seats` | Admin only | Add capacity to an event |

Registration, login and event-listing endpoints are documented in Swagger UI.

## Design Decisions

**Atomic capacity updates.** A "read the available seats, then write" approach can oversell when two requests arrive together. Capacity is checked and decremented in one conditional statement:

```sql
UPDATE events
SET available_seats = available_seats - :tickets
WHERE id = :id AND available_seats >= :tickets
```

If no row is updated, the booking is rejected. No external locking infrastructure is needed.

**Database-enforced seat uniqueness.** `BookedSeat` has a unique constraint on `(event_id, seat_label)`. If two users try to reserve the same seat at the same moment, only one succeeds; the other transaction is rolled back with a clear error.

**Safe cancellation.** Cancelling only succeeds if the booking is still `confirmed`, which prevents a duplicate cancellation from restoring capacity twice. It then deletes the booking's seat rows and increments the event's available seats.

**Dedicated admin endpoint.** Admin access is a separate route with an explicit role check, rather than a conditional inside the user route. The response includes customer name, email and event title so the panel can display them without extra requests.

## Screenshots

### Explore events

Landing page with the hero heading, filters for event name, venue, price range and dates, category chips, and event cards with category badges.

![Explore events](docs/screenshots/01-explore-events.png)

### Event details and booking

Event page for "Neon Lights Cyberpunk EDM Festival" showing venue, date and time, available seats (149 of 150 after a booking), ticket price, a ticket quantity field and the Confirm Booking button. The green banner confirms a successful booking.

![Event booking](docs/screenshots/02-event-booking.png)

### Registration

Create Account form with full name, email and password.

![Register](docs/screenshots/05-register.png)

### Sign in

Sign In form, shown here with the admin account.

![Sign in](docs/screenshots/03-sign-in.png)

### Admin panel

After signing in as the administrator, an "Admin Panel" button appears in the navigation. The "Customer Ticket Reservations" table lists every booking from every user with customer name, email, event, tickets, total paid and status.

![Admin panel](docs/screenshots/04-admin-panel.png)

## Testing

The backend has an automated test suite written with **pytest** and FastAPI's `TestClient`.

Run it from the `backend` folder with the virtual environment active:

```bash
pytest -v
```

### Result

```
====================== 20 passed, 11 warnings in 33.32s =======================
```

**20 of 20 tests pass.** The 11 warnings are deprecation notices only (`declarative_base()` moved in SQLAlchemy 2.0, `datetime.utcnow()` is deprecated, and `httpx` usage in Starlette's test client). They do not affect behaviour.

### What the tests cover

| Test file | Tests | What it verifies |
|---|---|---|
| `test_auth.py` | 7 | Register (success, duplicate email, invalid payload), login (success, invalid credentials), and the current-user endpoint (authorized and unauthorized) |
| `test_events.py` | 3 | Admin can create an event; event listing; search by category and keyword |
| `test_bookings.py` | 3 | Successful booking; booking more tickets than available is rejected; booking a past event is rejected |
| `test_admin_and_cancel.py` | 3 | Admin can add seats to an event; cancelling restores seats; cancelling twice fails |
| `test_rbac.py` | 2 | Unauthenticated requests get `401`; customers get `403` on the create, update, add-seats and delete event routes |
| `test_concurrency.py` | 1 | Concurrent seat reservations against a real database |
| `test_main.py` | 1 | Health check endpoint responds |
| **Total** | **20** | **20 passed** |

The full output of the final run is saved in [`backend/test-report.txt`](backend/test-report.txt).

### Issues found and fixed through testing

The first full run had 8 failures. All traced back to missing admin routes: `POST /api/events` (create), `PUT /api/events/{id}` (update), `DELETE /api/events/{id}` (delete) and `POST /api/events/{id}/add-seats`. After adding those routes with admin-only access, the suite went from 12 passing to 20 passing.

## My AI Usage

### Tools used

I used **Claude (Anthropic)** through the claude.ai chat interface. I did not use any other AI tool, such as Copilot, ChatGPT or Gemini.

### How I used it

I used Claude mainly as a debugging partner and code reviewer while building and fixing the booking flow, plus for documentation.

1. **Finding the cause of a booking crash.** Clicking "Confirm Booking" showed a generic connection error in the browser. Claude explained that FastAPI was probably crashing and that the browser was hiding the real error, so I read the Uvicorn terminal and pasted the traceback. It showed `TypeError: 'seat_numbers' is an invalid keyword argument for Booking`: my router passed a column the model did not have. Claude then helped me bring the model and the router back in sync. It also spotted that `timezone` was used but not imported in `models.py`.

2. **Fixing the seat reservation model.** The router created `BookedSeat` rows with `event_id` and `seat_label`, but my model only had `seat_number` and no `event_id`, and it had no unique constraint. Claude suggested the corrected model with a unique constraint on event and seat, which is what makes the seat reservation safe under concurrent requests. Because the table changed, I deleted the SQLite file and re-ran my seed script.

3. **The admin panel showing no bookings.** Claude's first suggestion, letting admins skip the user filter on `/api/bookings/me`, was a guess and did not fix it. I then opened the browser's Network tab and found that the panel was calling `/api/admin/bookings` and getting a `404`. With that evidence Claude helped me add the admin endpoint with a role check. The table then loaded but customer name, email and event were blank, because the response only contained the booking's own columns. We changed the endpoint to include customer and event details, and the panel now shows them correctly.

4. **Documentation.** I used Claude to draft this README and the setup instructions, which I then checked against my actual project and screenshots.

In every case I ran the code myself, checked the result in the browser or terminal, and decided what to keep. The overall design (FastAPI, SQLAlchemy and React) and the idea of enforcing capacity and seat uniqueness in the database were my own decisions.

### Reflection

AI made debugging much faster. Reading a long traceback and spotting a mismatch between a model and a router took seconds instead of the time I would have spent searching, and getting complete corrected files saved me from piecing together snippets. It was especially helpful with unfamiliar parts of SQLAlchemy, where it explained why a unique constraint is the right way to prevent double booking.

It was less reliable when it did not have enough information. Its first answer for the admin panel was a guess, and the real fix only came after I checked the Network tab and gave it the status code and URL. That taught me to give an AI concrete evidence (the traceback, the failing request, the actual file) instead of a vague description, and not to trust a suggestion until I have run it.

It also changed how I work. I started reading error messages and responses carefully before asking for help, because the quality of the answer depended on the quality of what I gave it. Repeatedly deleting and recreating my database after schema changes showed me why real projects need migrations, which is the first thing I would add next. Overall, AI worked best as a fast reviewer and explainer, while I stayed responsible for the design, for testing every change, and for understanding the code well enough to explain it.

### AI co-authorship in commits

Every commit where Claude helped carries a co-author trailer, for example:

```
fix: align Booking model with booking router

Used Claude to diagnose the TypeError from the traceback; applied and
tested the change manually.

Co-authored-by: Claude <noreply@anthropic.com>
```

### Chat history

My complete, unedited Claude conversations are stored in the [`prompts/`](prompts/) folder.

## Known Limitations and Future Improvements

- Add **Alembic** migrations instead of `create_all`, so schema changes do not require resetting the database
- Add a seat map in the UI so users can pick specific seats (the API already supports seat labels)
- Add concurrency tests that fire simultaneous booking requests at the same seats
- Add a temporary seat hold during checkout, and a queue (for example Redis) for flash-sale traffic
- Add pagination and filtering to the admin bookings endpoint
- Let admins cancel or manage any booking
- Add a payment step
- Show server error messages in the UI instead of a generic failure message
- Move secrets and configuration into environment variables for deployment
- Set the user role on the server. Registration currently accepts a `role` field from the client (used by the tests), so anyone could register as an admin; this must be closed before real use
- Replace deprecated `datetime.utcnow()` and `declarative_base()` calls to clear the test warnings
