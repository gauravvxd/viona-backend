# V.I.O.N.A. Backend

Production-ready backend foundation built with **FastAPI** — user registration/login (JWT + refresh tokens), user profile APIs, PostgreSQL, centralized error handling, request validation, rate limiting, logging, Docker, and unit tests.

## Tech Stack

- **FastAPI** — async web framework, auto-generated OpenAPI/Swagger docs
- **PostgreSQL + SQLAlchemy** — persistence and ORM
- **Pydantic v2** — request/response validation and settings management
- **python-jose** — JWT access + refresh token issuance/verification
- **passlib (bcrypt)** — password hashing
- **slowapi** — rate limiting
- **pytest** — unit tests (run against an in-memory SQLite DB, no external services needed)
- **Docker + docker-compose** — containerized app + database

## Project Structure

```
app/
  main.py              # app entrypoint, middleware, exception handlers, routers
  core/
    config.py          # environment-based settings (pydantic-settings)
    security.py        # password hashing, JWT creation/verification
    exceptions.py       # centralized error handling
  db/
    database.py         # SQLAlchemy engine/session
  models/
    user.py             # User ORM model
  schemas/
    user.py             # Pydantic request/response schemas
  api/
    deps.py              # shared dependencies (get_current_user)
    v1/
      auth.py            # register, login, refresh
      users.py            # profile get/update
tests/
  test_auth.py           # auth + profile unit tests
```

## Setup (Local, without Docker)

1. Create a virtual environment and install dependencies:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in a real `SECRET_KEY` and your local `DATABASE_URL`:
   ```bash
   cp .env.example .env
   ```
3. Make sure PostgreSQL is running locally and the database in `DATABASE_URL` exists.
4. Run the app:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open the interactive API docs at `http://localhost:8000/docs`.

## Setup (Docker)

```bash
cp .env.example .env
docker compose up --build
```

This starts PostgreSQL and the API together. The API is available at `http://localhost:8000/docs`.

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests run against an isolated in-memory SQLite database, so no external database is required to run them.

## API Overview

| Method | Endpoint                  | Description                        | Auth required |
|--------|----------------------------|-------------------------------------|----------------|
| POST   | `/api/v1/auth/register`    | Create a new account                | No             |
| POST   | `/api/v1/auth/login`       | Log in, receive access+refresh token| No             |
| POST   | `/api/v1/auth/refresh`     | Exchange refresh token for new pair | No             |
| GET    | `/api/v1/users/me`         | Get current user's profile          | Yes (Bearer)   |
| PUT    | `/api/v1/users/me`         | Update current user's profile       | Yes (Bearer)   |

Full request/response schemas are available in Swagger at `/docs` and ReDoc at `/redoc`.

## Notes on Design Decisions

See `ARCHITECTURE.md` for the reasoning behind the stack and structure choices, plus known trade-offs and next steps.
