# FastAPI + PostgreSQL + JWT Boilerplate

A minimal, production-shaped starter for FastAPI backends: async PostgreSQL access, JWT-based auth with a revocable refresh token, and Alembic migrations. Built to be simple enough to read end to end in one sitting.

## Tech stack

- **FastAPI** — web framework
- **PostgreSQL** (async, via `asyncpg`) — database
- **SQLAlchemy 2.0** — ORM
- **Alembic** — schema migrations
- **python-jose** — JWT encode/decode
- **passlib[bcrypt]** — password hashing
- **uv** — dependency management
- **Docker Compose** — local run environment

## Project structure

```
app/
  main.py          # FastAPI app + router registration
  config.py        # settings, loaded from .env
  database.py       # async engine, session, Base, get_db dependency
  models.py         # SQLAlchemy models (User, RefreshToken)
  schemas.py         # Pydantic request/response schemas
  security.py        # password hashing, JWT creation, get_current_user
  routes/
    auth.py           # register, login, refresh, logout, me

alembic/               # migration environment + generated migrations
docker/Dockerfile
docker-compose.yml
pyproject.toml         # dependencies (managed with uv)
```

## Running locally (Docker)

1. Copy the example env file and adjust values if needed:

   ```
   cp .env.example .env
   ```

2. Build and start everything:

   ```
   docker compose up --build
   ```

   This starts Postgres, waits for it to report healthy, then runs `alembic upgrade head` before starting the API — so the database schema is always up to date on startup.

3. Open the interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

To reset the database completely (drops all data and reruns migrations from scratch):

```
docker compose down -v
docker compose up --build
```

## Environment variables

| Variable | Description |
|---|---|
| `DATABASE_URL` | Async Postgres connection string (`postgresql+asyncpg://...`) |
| `SECRET_KEY` | Signing key for access tokens — change this in any real deployment |
| `ALGORITHM` | JWT signing algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime (default `5`) |
| `REFRESH_TOKEN_EXPIRE_HOURS` | Refresh token lifetime (default `4`) |

## API endpoints

| Method | Path | Auth required | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Create a new user |
| POST | `/auth/login` | No | Exchange email + password for an access token and refresh token |
| POST | `/auth/refresh` | No (refresh token in body) | Exchange a valid refresh token for a new access token |
| POST | `/auth/logout` | No (refresh token in body) | Revoke a refresh token |
| GET | `/auth/me` | Yes (Bearer access token) | Return the current authenticated user |
| GET | `/health` | No | Health check |

Authenticated requests use a standard `Authorization: Bearer <access_token>` header (HTTP Bearer scheme).

## Auth design

Access tokens are short-lived (5 minutes) signed JWTs, verified statelessly on every request with no database lookup — that's what keeps request auth fast.

The tradeoff of a stateless JWT is that it can't be cancelled once issued: if a token is stolen, it stays valid until it naturally expires, even after the user logs out. To fix that without giving up the speed of JWTs for regular requests, this project uses the standard access + refresh token pattern:

- The **access token** is what gets sent on every API call. It's a JWT and is never stored in the database.
- The **refresh token** is a random opaque string (not a JWT), stored in the `refresh_tokens` table along with an expiry and a `revoked` flag. It's only used to obtain new access tokens via `/auth/refresh`, and it lives much longer (4 hours).
- On **logout**, the refresh token is marked `revoked = true` in the database. Any future `/auth/refresh` call with that token is rejected immediately.

This means a stolen access token is only exploitable for a maximum of 5 minutes, and logout immediately kills the ability to mint new ones — a good balance between performance and the ability to revoke access.

## Migrations

Schema changes are managed with Alembic. To generate a new migration after changing a model in `app/models.py`:

```
docker compose run --rm app uv run alembic revision --autogenerate -m "describe the change"
```

Migrations are applied automatically on container startup (see the `app` service `command` in `docker-compose.yml`), so there's no separate manual step needed in normal use.
