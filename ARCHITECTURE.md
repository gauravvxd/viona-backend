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
