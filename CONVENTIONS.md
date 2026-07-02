# CONVENTIONS.md

Patterns and standards that keep the codebase consistent.

## Query parameters

| Use case | Convention | Example |
|---|---|---|
| Pagination | `skip: int = 0`, `limit: int = 100` | Always these names, always validated in service (skip ≥ 0, 1 ≤ limit ≤ 1000) |
| Search by field | Named after the model field | `nombre: str` — not `search`, `q`, or `query` |
| Threshold filter | `umbral: int = <default>` | `umbral: int = 10` |
| Resource ID | Path parameter | `/{entity_id}: UUID` — never a query param |

## Code style

- **Type hints** on every function signature and return type.
- **Imports**: stdlib → third-party → local. Always absolute from project root (`from app.db.sessions import get_db`, never relative).
- **Constants** in use cases as class attributes: `MIN_STOCK = 0`, `MAX_STOCK = 10000`, `MIN_PRICE = Decimal("0.01")`.
- **No comments** except when the *why* is non-obvious. Never comment what the code does.

## Tests

### Run
```bash
uv run pytest tests/ -v
uv run pytest tests/ -v -k "TestCreateProduct"
uv run pytest tests/ --cov=app
```

### Structure and naming
- All tests: `async def`.
- Test classes: `TestCreateEntity`, `TestGetEntity`, `TestUpdateEntity`, `TestDeleteEntity`.
- Test methods: `test_create_entity_success`, `test_create_entity_duplicate`, `test_create_entity_invalid_price`.
- Use `pytest.raises` for expected exceptions; verify the message with `assert "field" in str(exc.value).lower()`.

### Prerequisites

Tests connect directly to `TEST_DATABASE_URL` — they are **completely independent of Docker**. Whether the `db` container in `docker-compose.local.yml` is running or commented out makes no difference. The tests work as long as `TEST_DATABASE_URL` points to any reachable PostgreSQL instance (local, Docker, or remote).

Add `TEST_DATABASE_URL` to `.env` pointing to a dedicated test database and create it once:

```bash
psql -U postgres -c "CREATE DATABASE dbname_test;"
```

```env
TEST_DATABASE_URL=postgresql://user:password@localhost:5432/dbname_test
```

### Fixtures (`conftest.py`)

Real PostgreSQL, isolated per test via TRUNCATE. Chain: `db_engine → db_session → repo → service → entity_data`.

- `db_engine`: creates async engine, runs `SQLModel.metadata.create_all`, disposes after test.
- `db_session`: opens session, yields, then **TRUNCATES all tables** (except `alembic_version`) with `RESTART IDENTITY CASCADE`.
- Uses `pytest_asyncio.fixture(loop_scope="function", scope="function")` and `async_sessionmaker`.

### Simulating DB errors
```python
from unittest.mock import AsyncMock, patch
from sqlalchemy.exc import SQLAlchemyError

with patch.object(repo.db, "commit", new_callable=AsyncMock, side_effect=SQLAlchemyError("error")):
    with pytest.raises(CreateException):
        await repo.create(data)
```

## Dev commands

```bash
# Run server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8020

# Dependencies
uv add <package>
uv remove <package>

# Lint + format
uv run ruff check . --fix && uv run ruff format .

# Docker
docker compose -f docker-compose.local.yml up --build

# Migrations
uv run alembic revision --autogenerate -m "description"
uv run alembic upgrade head
uv run alembic downgrade -1
```

> `.dockerignore` excludes `.venv`. Docker always builds its own Linux venv during image build — never mount or copy the local one into the container.

## Adding a new entity — checklist

1. `app/models/<entity>.py` — 4 classes: `Entity`, `EntityCreate`, `EntityUpdate`, `EntityResponse`. Include `created_at` / `updated_at` following the timestamp pattern in ARCHITECTURE.md
2. `app/repositories/<entity>_repository.py` — CRUD methods
3. `app/services/<entity>/` — facade + use case files
4. `app/api/deps.py` — add `EntityDeps`
5. `app/api/<entity>.py` — router with endpoints
6. `app/main.py` — include router
7. `app/exceptions.py` — add entity-specific exceptions if needed
8. `alembic/` — generate and apply migration
9. `tests/repositories/` + `tests/services/` — test files
