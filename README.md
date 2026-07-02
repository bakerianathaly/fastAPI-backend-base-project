# FastAPI + SQLModel Base Project

> Production-ready base project for building RESTful APIs with FastAPI, SQLModel, and an async PostgreSQL stack.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115.0-009688?style=flat&logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-0.0.22-informational?style=flat)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=flat&logo=postgresql&logoColor=white)
![uv](https://img.shields.io/badge/uv-package%20manager-DE5FE9?style=flat)
![Tests](https://img.shields.io/badge/tests-43%20passed-brightgreen?style=flat)
![License](https://img.shields.io/badge/license-MIT-blue?style=flat)

---

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI 0.115.0 |
| ORM | SQLModel 0.0.22 (SQLAlchemy + Pydantic) |
| Database | PostgreSQL 16 (async via `asyncpg`) |
| Migrations | Alembic 1.13.3 |
| Runtime | Python 3.12 |
| Package manager | uv |
| Containerization | Docker (multi-stage, `python:3.12-slim`) |
| Testing | pytest + pytest-asyncio (SQLite in-memory) |
| Linting | Ruff |

---

## 📋 Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- [uv](https://docs.astral.sh/uv/getting-started/installation/) (for local development without Docker)
- Python 3.12 (managed automatically by uv)
- PostgreSQL 16 — required for both the application and the test suite

---

## ⚙️ Installation

### Option A — Docker (recommended)

```bash
# 1. Clone the repository
git clone <repository-url>
cd fastapi-sqlmodel-base

# 2. Copy environment file
cp .env.example .env
# Edit .env with your database credentials

# 3. Build and start
docker compose -f docker-compose.local.yml up --build
```

The API will be available at `http://localhost:8020`.

### Option B — Local with uv

```bash
# 1. Clone the repository
git clone <repository-url>
cd fastapi-sqlmodel-base

# 2. Install dependencies and create virtual environment
uv sync

# 3. Copy environment file
cp .env.example .env
# Edit .env with your database credentials

# 4. Apply migrations
uv run alembic upgrade head

# 5. Start the development server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8020
```

> **Using the local PostgreSQL container?**
> In `docker-compose.local.yml` there is a commented `db` service. Uncomment it along with the `depends_on` block and the `volumes` section at the bottom of the file. The database host must be `db` (the service name), not `localhost`.

---

## 🔐 Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```env
# Required
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
SCHEMA_NAME=public

# Required only if using the local PostgreSQL container
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=dbname
```

| Variable | Description |
|---|---|
| `DATABASE_URL` | Full PostgreSQL connection string |
| `SCHEMA_NAME` | PostgreSQL schema to use (default: `public`) |
| `POSTGRES_USER` | DB username — only needed for the local Docker container |
| `POSTGRES_PASSWORD` | DB password — only needed for the local Docker container |
| `POSTGRES_DB` | Database name — only needed for the local Docker container |

---

## 🚀 Development

### Start the server

```bash
# Docker
docker compose -f docker-compose.local.yml up --build

# Local
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8020
```

### Manage dependencies

```bash
uv add <package>       # add dependency
uv remove <package>    # remove dependency
```

> Always run `uv add / uv remove` locally — Docker reads `uv.lock` but never modifies it.

### Lint and format

```bash
uv run ruff check . --fix && uv run ruff format .
```

### Database migrations

```bash
# Generate migration from model changes
uv run alembic revision --autogenerate -m "description"

# Apply pending migrations
uv run alembic upgrade head

# Rollback one migration
uv run alembic downgrade -1

# Check current state
uv run alembic current
```

---

## 🧪 Tests

Tests run against a **dedicated PostgreSQL database** — same engine as production.

**Setup (once):**

```bash
# 1. Create the test database
psql -U postgres -c "CREATE DATABASE dbname_test;"

# 2. Add TEST_DATABASE_URL to your .env
TEST_DATABASE_URL=postgresql://user:password@localhost:5432/dbname_test
```

```bash
# Run all tests
uv run pytest tests/ -v

# Run a specific test class
uv run pytest tests/ -v -k "TestCreateProduct"

# Run with coverage report
uv run pytest tests/ --cov=app --cov-report=term-missing
```

**Current coverage:** 43 tests across repositories and services.

```
tests/
├── conftest.py                     # shared fixtures (db_session, repo, service)
├── repositories/
│   └── test_product_repository.py  # 16 tests
└── services/
    ├── test_create_product.py      # 8 tests
    ├── test_get_product.py         # 11 tests
    ├── test_update_product.py      # 7 tests
    └── test_delete_product.py      # 2 tests (+ 1 via delete service)
```

---

## 📡 API Reference

Interactive documentation is available at:
- **Swagger UI**: `http://localhost:8020/docs`
- **ReDoc**: `http://localhost:8020/redoc`

### Response format

Every endpoint returns the same wrapper:

```json
{
  "success": true,
  "message": "Producto creado exitosamente",
  "outcome": [ { "id": "...", "name": "...", "price": 99.99 } ],
  "errors": []
}
```

| Field | Type | Description |
|---|---|---|
| `success` | `bool` | Whether the operation succeeded |
| `message` | `string` | Human-readable result message |
| `outcome` | `array` | Result data (always a list) |
| `errors` | `array` | Error details if applicable |

### Status codes

| Code | Meaning |
|---|---|
| `200` | Success |
| `201` | Resource created |
| `204` | Resource not found (no body) |
| `400` | Validation error, business rule violation, or DB error |

---

### Products — `/api/v1/productos`

#### `POST /api/v1/productos/` — Create product

```bash
curl -X POST http://localhost:8020/api/v1/productos/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Metformina 850mg",
    "description": "Antidiabético oral",
    "price": 12.50,
    "stock": 100
  }'
```

#### `GET /api/v1/productos/` — List products

```bash
curl "http://localhost:8020/api/v1/productos/?skip=0&limit=20"
```

| Query param | Default | Description |
|---|---|---|
| `skip` | `0` | Number of records to skip |
| `limit` | `100` | Max records returned (1–1000) |

#### `GET /api/v1/productos/buscar` — Search by name

```bash
curl "http://localhost:8020/api/v1/productos/buscar?name=Metformina"
```

#### `GET /api/v1/productos/bajo-stock` — Low stock filter

```bash
curl "http://localhost:8020/api/v1/productos/bajo-stock?threshold=10&skip=0&limit=50"
```

#### `GET /api/v1/productos/{id}` — Get by ID

```bash
curl http://localhost:8020/api/v1/productos/3fa85f64-5717-4562-b3fc-2c963f66afa6
```

#### `PUT /api/v1/productos/{id}` — Update product

```bash
curl -X PUT http://localhost:8020/api/v1/productos/3fa85f64-5717-4562-b3fc-2c963f66afa6 \
  -H "Content-Type: application/json" \
  -d '{ "price": 15.00, "stock": 80 }'
```

#### `DELETE /api/v1/productos/{id}` — Delete product

```bash
curl -X DELETE http://localhost:8020/api/v1/productos/3fa85f64-5717-4562-b3fc-2c963f66afa6
```

#### `GET /health` — Health check

```bash
curl http://localhost:8020/health
# { "status": "ok" }
```

---

## 🐳 Docker Environments

| File | Purpose |
|---|---|
| `docker-compose.local.yml` | Local development with hot reload |
| `docker-compose.test.yml` | Isolated test runs |
| `docker-compose.prod.yml` | Production (4 workers, CloudWatch logs) |

```bash
# Production
docker compose -f docker-compose.prod.yml up -d

# View logs
docker compose -f docker-compose.local.yml logs -f
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Read [AGENTS.md](AGENTS.md), [ARCHITECTURE.md](ARCHITECTURE.md), [RULES.md](RULES.md), and [CONVENTIONS.md](CONVENTIONS.md) before writing code
4. Run tests before committing: `uv run pytest tests/ -v`
5. Run linter: `uv run ruff check . --fix && uv run ruff format .`
6. Open a Pull Request with a clear description of the changes

> All code must be written in English (identifiers, class names, function names, variable names, file names). Response messages to the client may be in Spanish.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).
