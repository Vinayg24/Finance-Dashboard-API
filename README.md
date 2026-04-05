# Finance Dashboard API

Backend service for a finance dashboard: user accounts with roles, financial transaction records (with soft delete), and aggregated dashboard metrics. Built for clarity and straightforward deployment (SQLite locally, PostgreSQL in production).

## Tech stack

| Layer | Choice |
|--------|--------|
| API | FastAPI (async route handlers) |
| Server | Uvicorn |
| Validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x (async) |
| Migrations | Alembic (async online migrations) |
| Auth | JWT (`python-jose`), Bearer tokens |
| Passwords | bcrypt (direct library, not passlib) |
| Database | SQLite + `aiosqlite` for local dev; PostgreSQL + `asyncpg` for production |

## Project layout

- `app/main.py` — FastAPI app, CORS, global exception handlers (consistent error JSON)
- `app/core/` — settings (`pydantic-settings`), JWT helpers, `get_current_user`
- `app/db/` — declarative base, async engine/session, `get_db`
- `app/models/` — SQLAlchemy models (`User`, `FinancialRecord`)
- `app/schemas/` — request/response models
- `app/services/` — business logic (routes stay thin)
- `app/middlewares/role_guard.py` — `require_role(...)` dependency factory
- `app/api/v1/routes/` — versioned HTTP routes
- `alembic/` — migrations
- `scripts/seed.py` — optional admin + sample data

## Local setup

1. **Clone** this repository and enter the project directory.

2. **Create a virtual environment** (Python 3.11+ recommended):

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

4. **Environment variables** — copy `.env.example` to `.env` and set at least:

   - `SECRET_KEY` — long random string used to sign JWTs
   - `DATABASE_URL` — async SQLAlchemy URL, for example:
     - SQLite: `sqlite+aiosqlite:///./finance.db`
     - PostgreSQL: `postgresql+asyncpg://user:password@localhost:5432/finance`

5. **Run migrations**:

   ```bash
   alembic upgrade head
   ```

6. **Seed** (optional — idempotent admin + sample rows when the DB is empty of records):

   ```bash
   python scripts/seed.py
   ```

   Optional env vars: `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD`, `SEED_ADMIN_NAME` (defaults are in `scripts/seed.py`).

7. **Run the API**:

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   Interactive docs: `http://localhost:8000/docs`

## API reference

Unless noted, JSON bodies use `Content-Type: application/json`. Authenticated routes expect:

`Authorization: Bearer <access_token>`

### Endpoints

| Method | Path | Auth | Role | Query / body | Example success response |
|--------|------|------|------|----------------|---------------------------|
| POST | `/api/v1/auth/register` | No | — | Body: `{ "name", "email", "password" }` | `{ "id", "name", "email", "role": "viewer", "is_active": true, "created_at": "..." }` |
| POST | `/api/v1/auth/login` | No | — | Body: `{ "email", "password" }` | `{ "access_token": "...", "token_type": "bearer" }` |
| GET | `/api/v1/users` | Yes | `admin` | — | `[ { "id", "name", "email", "role", "is_active", "created_at" }, ... ]` |
| PATCH | `/api/v1/users/{user_id}` | Yes | `admin` | Body: optional `{ "role": "viewer"\|"analyst"\|"admin", "is_active": boolean }` | Single user object as above |
| GET | `/api/v1/records` | Yes | `viewer`, `analyst`, `admin` | `page` (default 1), `page_size` (default 20, max 100). **Analyst/admin only:** `type`, `category`, `date_from`, `date_to` | `{ "items": [...], "page", "page_size", "total" }` |
| POST | `/api/v1/records` | Yes | `admin` | Body: `{ "amount" > 0, "type": "income"\|"expense", "category", "date", "notes"? }` | Full record object |
| GET | `/api/v1/records/{id}` | Yes | `viewer`, `analyst`, `admin` | — | Full record object |
| PUT | `/api/v1/records/{id}` | Yes | `admin` | Body: any of `amount`, `type`, `category`, `date`, `notes` | Full record object |
| DELETE | `/api/v1/records/{id}` | Yes | `admin` | — | `204 No Content` (soft delete) |
| GET | `/api/v1/dashboard/summary` | Yes | `viewer`+ | — | `{ "total_income", "total_expenses", "net_balance" }` |
| GET | `/api/v1/dashboard/category-breakdown` | Yes | `viewer`+ | — | `[ { "category", "total" }, ... ]` (expense totals per category) |
| GET | `/api/v1/dashboard/monthly-trends` | Yes | `viewer`+ | — | `[ { "year_month": "YYYY-MM", "income", "expense" }, ... ]` |
| GET | `/api/v1/dashboard/recent-transactions` | Yes | `viewer`+ | — | `{ "items": [ ... up to 10 records ] }` |

**Query parameter name for record type:** use `type` (e.g. `GET /api/v1/records?type=income`).

### Error response shape

Non-2xx responses (and validation failures) use:

```json
{
  "success": false,
  "message": "Human-readable message",
  "errors": []
}
```

Validation problems populate `errors` with Pydantic-style error objects. HTTP status codes: `400` invalid input, `401` unauthenticated, `403` forbidden, `404` not found, `500` server error.

## Role permissions

| Capability | viewer | analyst | admin |
|------------|--------|-----------|-------|
| Register / login | Yes | Yes | Yes |
| List users / change roles / activate users | No | No | Yes |
| List records (pagination only) | Yes | — | Yes |
| List records with filters (`type`, `category`, `date_from`, `date_to`) | No | Yes | Yes |
| View single record | Yes | Yes | Yes |
| Create / update / delete records | No | No | Yes (delete is soft delete) |
| All dashboard endpoints | Yes | Yes | Yes |

## Assumptions and design decisions

- **JWT**: Access tokens only (no refresh flow). Claims include `sub` (user id as string), `exp`, plus optional `email` and `role` for debugging; authorization uses the database-backed user and role on each request.
- **Dashboard scope**: Aggregates and recent transactions include **all non-deleted** records in the database (not scoped per user). Suitable for a single-tenant internal tool; multi-tenant or per-user dashboards would add `created_by` filters.
- **Category breakdown**: Totals are **expenses only**, grouped by category (common budgeting view). Income categories are visible via record listing and filters.
- **Soft delete**: Rows stay in the database with `is_deleted = true`; list/detail endpoints only expose non-deleted rows.
- **Password hashing**: `bcrypt` is used directly (version pinned to 4.x) for predictable behavior with current libraries.
- **Migrations**: Initial migration targets SQLite-compatible DDL; PostgreSQL generally works with the same revision, but production PostgreSQL deployments should validate migrations in a staging environment.

## Known tradeoffs

- **Validation HTTP code**: Request body/query validation errors return **400** with the unified error envelope (instead of FastAPI’s default 422) for consistency with the spec.
- **No refresh tokens**: Clients must re-login when the access token expires (`ACCESS_TOKEN_EXPIRE_MINUTES` in `.env`).
- **Alembic offline mode**: Uses the synchronous URL derived from `DATABASE_URL` for `--sql` style offline generation; online upgrades use the async URL.

## License

Use and modify as needed for your project.
