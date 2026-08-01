# Architecture & Technology Choices

## Why FastAPI

FastAPI was chosen over Express/NestJS because it gives auto-generated, always-in-sync Swagger/OpenAPI docs for free from Pydantic type hints, has async support built in, and Pydantic v2 gives strong request validation with almost no boilerplate — all of which map directly onto this task's requirements.

## Why PostgreSQL + SQLAlchemy

PostgreSQL was chosen for real relational guarantees (unique constraints on email, ACID transactions on profile updates) over MongoDB, since user accounts are inherently relational data with a fixed, well-known shape. SQLAlchemy's ORM keeps the model layer decoupled from raw SQL and gives a clean path to Alembic migrations as the schema grows.

## Layered Structure

The project separates concerns into `core` (config/security/error-handling — cross-cutting, no business logic), `db` (persistence setup only), `models` (ORM schema), `schemas` (API contracts, deliberately separate from ORM models so internal fields like `hashed_password` never leak into responses), and `api/v1` (route handlers). This keeps each layer independently testable and makes it straightforward to add `api/v2` later without breaking existing clients.

## Authentication Design

- Passwords are hashed with bcrypt via passlib — never stored or logged in plaintext.
- JWTs carry a `type` claim (`access` vs `refresh`) so a refresh token can never be used to authenticate a normal request, and vice versa — this is enforced explicitly in `deps.py` and the `/auth/refresh` handler rather than relying on expiry alone.
- Access tokens are short-lived (30 min default); refresh tokens are long-lived (7 days default) and only usable against the `/auth/refresh` endpoint to mint a new pair.

## Error Handling & Validation

All errors funnel through a small set of exception handlers registered in `main.py`, so every error response — whether a validation failure, an application-level error (duplicate email, bad credentials), or an unexpected exception — returns the same consistent JSON shape (`{"success": false, "error": ...}`). Request validation is handled entirely by Pydantic schemas at the route boundary, so invalid input never reaches business logic.

## Cross-Cutting Concerns

- **Logging**: a lightweight middleware logs method, path, and response status for every request.
- **Rate limiting**: slowapi enforces a default 100 requests/minute per client IP, guarding the auth endpoints against brute-force attempts.
- **Docker**: the app and PostgreSQL run as separate services via docker-compose, with a healthcheck gating app startup on the DB being ready — this mirrors how the service would be deployed.

## Known Trade-offs / Next Steps

- Refresh tokens are currently stateless JWTs rather than being persisted server-side, so there's no way to revoke a single refresh token before it expires (a logout endpoint that blacklists tokens, e.g. via Redis, would be the natural next step).
- Alembic is included in requirements for migrations, but the current setup uses `Base.metadata.create_all()` on startup for simplicity — a real production rollout should switch to versioned Alembic migrations.
- Test coverage focuses on the auth and profile happy/error paths; broader coverage (token expiry edge cases, concurrent registration) would be the next addition given more time.


## Calendar & Timetable API Design

The Calendar Engine is responsible for generating and managing calendar events based on the user's timetable, exams, and assignments. It provides APIs for creating, updating, retrieving, and deleting calendar events, as well as generating daily schedules and upcoming events. These APIs are designed to keep the frontend synchronized with the user's academic schedule.

### Generate Calendar Events

**POST** `/api/v1/calendar/generate`

Generates calendar events automatically from the user's timetable.

**Response**

```json
{
  "success": true,
  "message": "Calendar events generated successfully"
}
```

---

### Create Calendar Event

**POST** `/api/v1/calendar/events`

Creates a new calendar event.

**Request**

```json
{
  "title": "Operating Systems",
  "description": "Regular Lecture",
  "type": "class",
  "startDateTime": "2026-08-01T09:00:00",
  "endDateTime": "2026-08-01T10:00:00",
  "location": "Room 204"
}
```

**Response**

```json
{
  "success": true,
  "eventId": "event001"
}
```

---

### Get Daily Schedule

**GET** `/api/v1/calendar/daily?date=2026-08-01`

Returns all scheduled events for the specified day.

**Response**

```json
{
  "date": "2026-08-01",
  "events": [
    {
      "title": "Operating Systems",
      "startTime": "09:00",
      "endTime": "10:00"
    }
  ]
}
```

---

### Get Upcoming Events

**GET** `/api/v1/calendar/upcoming`

Returns upcoming classes, exams, and assignments.

---

### Create Exam Event

**POST** `/api/v1/calendar/exams`

Creates exam events in the calendar.

---

### Update Calendar Event

**PUT** `/api/v1/calendar/events/{event_id}`

Updates an existing calendar event.

---

### Delete Calendar Event

**DELETE** `/api/v1/calendar/events/{event_id}`

Deletes an existing calendar event.

---

## Timetable APIs

### Get Timetable

**GET** `/api/v1/timetable`

Returns the user's timetable.

### Create Timetable

**POST** `/api/v1/timetable`

Creates a new timetable.

### Update Timetable

**PUT** `/api/v1/timetable/{id}`

Updates an existing timetable.

### Delete Timetable

**DELETE** `/api/v1/timetable/{id}`

Deletes a timetable.

---

## Telegram Notification Service Design

The Notification Engine is responsible for delivering timely reminders to users through Telegram. It works together with the Calendar Engine by monitoring upcoming events and triggering reminders before scheduled classes, exams, and assignment deadlines.

### Objectives

- Daily Schedule Notifications
- Class Reminders
- Exam Reminders
- Assignment Reminders

---

### Architecture

```
User
   │
   ▼
Calendar Engine
   │
   ▼
Reminder Scheduler
   │
   ▼
Notification Service
   │
   ▼
Telegram Bot API
   │
   ▼
Telegram User
```

---

### Workflow

1. The Calendar Engine generates calendar events from the timetable or exams.
2. The Reminder Scheduler runs at regular intervals and checks Firestore for due reminders.
3. The Notification Service formats the reminder message.
4. The Telegram Service sends the notification using the Telegram Bot API.
5. The notification status and delivery history are stored in Firestore for tracking.

---

### Firestore Collections

| Collection | Purpose |
|------------|---------|
| calendar_events | Stores calendar events |
| reminders | Stores reminder schedules |
| notifications | Stores notification history |

---

### Notification Types

| Type | Description |
|------|-------------|
| Daily Schedule | Morning summary of the day's schedule |
| Class Reminder | Sent before a scheduled lecture |
| Exam Reminder | Sent before an upcoming exam |
| Assignment Reminder | Sent before an assignment deadline |

---

### Future Improvements

- User-configurable reminder timings
- Push notification support
- Email notification support
- Rich Telegram messages with inline buttons
- Retry mechanism for failed notifications
- Notification analytics and delivery tracking
