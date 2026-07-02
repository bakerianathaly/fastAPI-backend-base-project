# ARCHITECTURE.md

## Layer flow

```
Endpoint → Service (use case) → Repository → DB (AsyncSession)
```

| Layer | Responsibility | Must NOT |
|---|---|---|
| **Endpoint** | Receive request, inject deps, convert exceptions → `HTTPException`, return `APIResponse[T]` | Contain business logic |
| **Service** | Apply business rules, orchestrate repository calls, raise domain exceptions | Touch DB directly |
| **Repository** | CRUD only — read and write operations against DB | Contain business logic |

## Service — Facade + Use Cases

One use case per file. The facade groups them:

```
app/services/<entity>/
├── <entity>_service.py   # Facade
├── create.py
├── get.py
├── update.py
└── delete.py
```

```python
class EntityService:
    def __init__(self, repository: EntityRepository):
        self.create = CreateEntity(repository)
        self.get    = GetEntity(repository)
        self.update = UpdateEntity(repository)
        self.delete = DeleteEntity(repository)
```

Usage in endpoint: `service.create.execute(data)`, `service.get.get_all(skip, limit)`.

## Models — 4 classes per entity (`app/models/<entity>.py`)

`Entity` (table=True) · `EntityCreate` (POST body) · `EntityUpdate` (PUT, all `Optional`) · `EntityResponse` (response schema)

Schema defines shape only (types, `max_length`). Business rules live in the service `_validate()` method.

### Timestamp fields — standard pattern

Every table model includes `created_at` and `updated_at` following this convention:

```python
created_at: datetime = Field(default_factory=datetime.now)
updated_at: datetime = Field(
    default_factory=datetime.now,
    sa_column_kwargs={
        "server_default": func.now(),
        "onupdate": func.now(),
    },
    nullable=False,
)
```

| Field | Who sets it | When |
|---|---|---|
| `created_at` | Python (`default_factory`) | At object creation — no DB server_default |
| `updated_at` | DB (`server_default` + `onupdate`) | On insert and on every UPDATE automatically |

- Use `DateTime()` — no timezone. Timezone is handled at the application level (`TIMEZONE = "America/Caracas"` in config).
- Both fields are `nullable=False` in the migration.
- `created_at` has no `server_default` — the Python default is the source of truth.
- `updated_at` has both `server_default` (initial insert) and `onupdate` (automatic on every UPDATE).

### Audit fields — standard pattern

Every table model also includes `created_by` and `updated_by` to track who performed each operation:

```python
created_by: Optional[uuid.UUID] = Field(default=None, sa_column=Column(UUID))
updated_by: Optional[uuid.UUID] = Field(default=None, sa_column=Column(UUID))
```

- Both are `Optional` with `default=None` — nullable in DB (`Column(UUID)` without `nullable=False`).
- Set from the authenticated user's UUID in the service layer once auth is implemented.
- Always included in `EntityResponse` so the client can see who created/updated the record.
- Never included in `EntityCreate` or `EntityUpdate` — they are server-side fields, not client input.

## Response wrapper — always `APIResponse[T]`

```json
{ "success": bool, "message": str, "outcome": [T, ...], "errors": [] }
```

Single result → `outcome=[item]`. No data → `outcome=[]`.
Return type when 204 is possible: `Response | APIResponse[T]`.

## Dependency injection (`app/api/deps.py`)

```python
class EntityDeps:
    @staticmethod
    def get_repository(db: AsyncSession = Depends(get_db)) -> EntityRepository:
        return EntityRepository(db)

    @staticmethod
    def get_service(repo: EntityRepository = Depends(get_repository)) -> EntityService:
        return EntityService(repo)
```

## Repository — query patterns

```python
# by PK
await self.db.get(Entity, entity_id)

# single with condition
result = await self.db.execute(select(Entity).where(Entity.field.ilike(value)))
return result.scalar_one_or_none()

# list with pagination + optional filter
result = await self.db.execute(
    select(Entity).where(Entity.field <= threshold).offset(skip).limit(limit)
)
return list(result.scalars().all())

# count
result = await self.db.execute(select(func.count()).select_from(Entity))
return result.scalar_one()

# write — always wrapped (see RULES.md)
try:
    self.db.add(entity)
    await self.db.commit()
    await self.db.refresh(entity)
    return entity
except Exception as e:
    await self.db.rollback()
    raise CreateException(f"Error creating entity: {e}") from e
```

## Alembic — gotchas

**Renames are not detected by autogenerate.** If you rename a model field, Alembic sees it as a `DROP` + `ADD` (data loss). Edit the generated migration manually:

```python
def upgrade() -> None:
    op.alter_column("products", "old_name", new_column_name="new_name")

def downgrade() -> None:
    op.alter_column("products", "new_name", new_column_name="old_name")
```

**New tables require the model to be imported in `app/models/__init__.py`.** Alembic uses `SQLModel.metadata` which only knows about models that have been imported. If the import is missing, `--autogenerate` produces an empty migration.

## File structure

```
app/
├── main.py
├── exceptions.py
├── api/          deps.py · health.py · <entity>.py
├── db/           sessions.py
├── models/       <entity>.py · api_response.py
├── repositories/ <entity>_repository.py
└── services/<entity>/  <entity>_service.py · create.py · get.py · update.py · delete.py
shared/
  config.py
tests/
  conftest.py
  repositories/  test_<entity>_repository.py
  services/      test_create/get/update/delete_<entity>.py
alembic/versions/
Docker/local/ · Docker/test/ · Docker/prod/
```
