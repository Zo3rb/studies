# FastAPI Backend Development Project

A progressive, production-ready FastAPI backend built through a structured learning path — from zero to a deployed full-stack application.

## Overview

This project follows a **progressive building approach**: each module adds a well-defined layer (routing, data, auth, background jobs, testing, frontend, deployment) on top of the previous one. By the end you have a single, cohesive codebase — a shipment/logistics backend with:

- **FastAPI** REST API (async, typed, auto-documented)
- **PostgreSQL** + **SQLModel** (async, migrations via Alembic)
- **Authentication** — OAuth2 + JWT, password hashing, Redis token blacklist, email/SMS verification
- **Background processing** — Celery + Redis, Flower monitoring
- **Testing** — pytest, async tests, dependency overrides, test DB
- **Frontend** — React + TypeScript, TanStack Query, Axios, auth-protected routes
- **Deployment** — Docker Compose (local), Render / AWS ECR + App Runner + API Gateway (cloud)

## Project Structure

```plain
FastAPI/
├── app/
│   ├── main.py                 # FastAPI app factory, lifespan, middleware
│   ├── core/
│   │   ├── config.py           # Settings via pydantic-settings (.env)
│   │   ├── security.py         # Password hashing, JWT encode/decode
│   │   └── database.py         # Async engine, sessionmaker, lifespan
│   ├── models/                 # SQLModel tables (User, Shipment, Tag, etc.)
│   ├── schemas/                # Pydantic request/response models
│   ├── api/
│   │   ├── deps.py             # FastAPI dependencies (DB, current_user, etc.)
│   │   ├── routes/             # Route modules (auth, shipments, tags, ...)
│   │   └── v1/                 # Versioned API router
│   ├── services/               # Business logic (email, sms, shipment events)
│   ├── tasks/                  # Celery tasks (background jobs)
│   ├── middleware/             # Custom middleware (logging, CORS, etc.)
│   └── exceptions/             # Custom exceptions + global handlers
├── migrations/                 # Alembic migration scripts
├── tests/
│   ├── conftest.py             # pytest fixtures (async client, test DB, overrides)
│   ├── unit/                   # Unit tests for services/utils
│   └── integration/            # API endpoint tests
├── frontend/                   # React + TypeScript (Vite)
│   ├── src/
│   │   ├── api/                # Axios client, TanStack Query hooks
│   │   ├── components/         # Shared UI components
│   │   ├── pages/              # Page components (Login, Dashboard, ...)
│   │   ├── context/            # Auth context, providers
│   │   └── routes/             # React Router setup with protected routes
│   └── package.json
├── docker/
│   ├── Dockerfile.api          # FastAPI image
│   ├── Dockerfile.frontend     # React build + nginx
│   └── docker-compose.yml      # Local stack: api, postgres, redis, celery, flower
├── scripts/                    # Utility scripts (seed, migrate, etc.)
├── .env.example                # Template for environment variables
├── pyproject.toml              # Project metadata, dependencies, tool config
├── uv.lock                     # Locked dependencies
└── README.md
```

## Quick Start (Local Development)

### Prerequisites

- **Python 3.12+**
- **uv** (recommended) or pip
- **Docker + Docker Compose** (for Postgres, Redis, Celery)
- **Node.js 20+** (for frontend)

### 1. Clone and configure

```bash
cd FastAPI
cp .env.example .env
# Edit .env with your secrets (DB URL, JWT secret, Redis URL, email/SMS keys)
```

### 2. Start infrastructure

```bash
docker compose -f docker/docker-compose.yml up -d
# Starts: postgres (5432), redis (6379), celery worker, flower (5555)
```

### 3. Install Python dependencies

```bash
uv sync
# or: pip install -e ".[dev]"
```

### 4. Run migrations

```bash
uv run alembic upgrade head
```

### 5. Start the API server

```bash
uv run fastapi dev app/main.py
# Or: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs: <http://localhost:8000/docs>
Flower (Celery monitor): <http://localhost:5555>

### 6. Start the frontend (separate terminal)

```bash
cd frontend
npm install
npm run dev
# Vite dev server at http://localhost:5173 (proxies /api to FastAPI)
```

## Environment Variables

| Variable                                                         | Description                                                                    | Required       |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------ | -------------- |
| `DATABASE_URL`                                                   | Async PostgreSQL URL (e.g. `postgresql+asyncpg://user:pass@localhost:5432/db`) | Yes            |
| `REDIS_URL`                                                      | Redis URL for Celery + token blacklist (e.g. `redis://localhost:6379/0`)       | Yes            |
| `SECRET_KEY`                                                     | JWT signing key (generate with `openssl rand -hex 32`)                         | Yes            |
| `ALGORITHM`                                                      | JWT algorithm (default: `HS256`)                                               | No             |
| `ACCESS_TOKEN_EXPIRE_MINUTES`                                    | Access token TTL (default: `30`)                                               | No             |
| `REFRESH_TOKEN_EXPIRE_DAYS`                                      | Refresh token TTL (default: `7`)                                               | No             |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`           | Email delivery (for verification/reset)                                        | If using email |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` | SMS delivery (Twilio)                                                          | If using SMS   |
| `FRONTEND_URL`                                                   | CORS origin for React dev server (default: `http://localhost:5173`)            | No             |

See `.env.example` for the full list with defaults.

## Development Workflow

### Database Migrations

```bash
# Create a new migration after model changes
uv run alembic revision --autogenerate -m "description"

# Apply migrations
uv run alembic upgrade head

# Rollback
uv run alembic downgrade -1
```

### Running Tests

```bash
# All tests
uv run pytest

# Only unit tests
uv run pytest tests/unit

# Only integration tests
uv run pytest tests/integration

# With coverage
uv run pytest --cov=app --cov-report=term-missing
```

### Code Quality

```bash
# Format
uv run ruff format .
uv run ruff check . --fix

# Type check
uv run mypy app/
```

### Adding Dependencies

```bash
# Runtime
uv add "package-name"

# Dev-only
uv add --dev "package-name"
```

## API Endpoints (v1)

| Method   | Path                            | Description                            | Auth          |
| -------- | ------------------------------- | -------------------------------------- | ------------- |
| `POST`   | `/api/v1/auth/register`         | Register new user                      | No            |
| `POST`   | `/api/v1/auth/login`            | Login, returns access + refresh tokens | No            |
| `POST`   | `/api/v1/auth/refresh`          | Refresh access token                   | Refresh token |
| `POST`   | `/api/v1/auth/logout`           | Blacklist refresh token                | Access token  |
| `GET`    | `/api/v1/users/me`              | Current user profile                   | Access token  |
| `POST`   | `/api/v1/shipments`             | Create shipment                        | Access token  |
| `GET`    | `/api/v1/shipments`             | List shipments (paginated, filterable) | Access token  |
| `GET`    | `/api/v1/shipments/{id}`        | Get shipment detail                    | Access token  |
| `PATCH`  | `/api/v1/shipments/{id}`        | Update shipment                        | Access token  |
| `DELETE` | `/api/v1/shipments/{id}`        | Delete shipment                        | Access token  |
| `POST`   | `/api/v1/shipments/{id}/events` | Add tracking event                     | Access token  |
| `GET`    | `/api/v1/tags`                  | List tags                              | Access token  |
| `POST`   | `/api/v1/tags`                  | Create tag                             | Access token  |

Full interactive docs at `/docs` (Swagger UI) or `/redoc`.

## Deployment

### Docker (Production Build)

```bash
# Build images
docker compose -f docker/docker-compose.yml -f docker/docker-compose.prod.yml build

# Run stack
docker compose -f docker/docker-compose.yml -f docker/docker-compose.prod.yml up -d
```

### Render (Simplest Cloud)

1. Connect GitHub repo to Render
2. Create **Web Service** for API (uses `docker/Dockerfile.api`)
3. Create **PostgreSQL** database
4. Create **Redis** instance
5. Create **Background Worker** for Celery (uses same image, command: `celery -A app.tasks.celery_app worker --loglevel=info`)
6. Add environment variables in Render dashboard
7. Deploy

### AWS (ECR + App Runner + API Gateway)

See `docs/aws-deployment.md` for step-by-step:

- Push images to ECR
- Create App Runner services (API + Celery worker)
- Provision RDS Postgres + ElastiCache Redis
- Configure API Gateway + custom domain
- Set up CloudWatch logging/alarms

## Learning Path (Module Order)

If you're following this as a structured course, work through the modules in order:

1. **Project Setup & FastAPI Basics** — uv, project structure, first endpoints, `/docs`
2. **Path & Query Parameters** — validation, type conversion, error responses
3. **Request Bodies & Pydantic Models** — schemas, validation, response models
4. **CRUD + SQLModel + SQLite** — models, sessions, dependency injection
5. **PostgreSQL + Async** — async engine, async sessions, connection pooling
6. **Alembic Migrations** — versioned schema changes
7. **Service Layer & Dependency Chaining** — clean architecture, testability
8. **Authentication** — register, login, JWT, OAuth2 password flow
9. **Token Refresh + Redis Blacklist** — logout, token rotation
10. **Email Verification + Password Reset** — URL-safe tokens, SMTP
11. **SMS Verification (Twilio)** — OTP delivery
12. **SQL Relations** — many-to-many, cascade, eager loading
13. **Background Tasks (Celery)** — worker, beat, Flower monitoring
14. **Error Handling & Middleware** — custom exceptions, logging, CORS
15. **Testing** — pytest, async client, test DB, dependency overrides
16. **Frontend (React + TS)** — Vite, TanStack Query, Axios, protected routes
17. **Docker & Local Compose** — multi-service dev stack
18. **Cloud Deployment** — Render → AWS pipeline

Each module has a corresponding tag in the repo: `git tag -l "module-*"`

## Contributing

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/amazing-thing`)
3. Make changes with tests
4. Run quality checks (`ruff`, `mypy`, `pytest`)
5. Submit a PR

## License

MIT — see `LICENSE` for details.

## Acknowledgments

- **FastAPI** by Sebastián Ramírez
- **SQLModel** by Sebastián Ramírez
- **Packt "Ultimate Guide to FastAPI and Backend Development"** — course structure inspiration
- **Corey Schafer** — foundational FastAPI tutorials
