# RULES.md

Hard rules. No exceptions unless explicitly discussed and agreed upon.

## Language — non-negotiable

**Everything in the codebase must be in English**: classes, functions, methods, variables, files, constants, parameters, and DB field names (model attributes, column names, table names).

The only exception — and only when the project itself is in Spanish — are **response messages** sent to the client and **code comments**.

```python
# Correct
class Product(SQLModel, table=True):
    __tablename__ = "products"
    name: str
    description: Optional[str]
    price: Decimal
    stock: int

# Wrong
class Producto(SQLModel, table=True):
    __tablename__ = "productos"
    nombre: str
    descripcion: Optional[str]
    precio: Decimal

# Correct — response message in Spanish is fine
return APIResponse(success=True, message="Producto creado exitosamente", outcome=[result])
```

## HTTP status codes

| Situation | Code |
|---|---|
| POST success | 201 |
| GET / PUT / DELETE success | 200 |
| Resource not found | 204 — no body, return `Response(status_code=204)` |
| Validation error, business rule, duplicate, DB error | 400 |

## Exception ownership

| Exception | Layer | Trigger |
|---|---|---|
| `ValidationException` | Service | Business rule violated |
| `EntityNotFoundException` | Service | Required resource missing |
| `EntityAlreadyExistsException` | Service | Duplicate on unique field |
| `CreateException` | Repository | DB INSERT failure |
| `UpdateException` | Repository | DB UPDATE failure |
| `DeleteException` | Repository | DB DELETE failure |

All exceptions defined in `app/exceptions.py`. Endpoints convert them to `HTTPException` — never let domain exceptions leak to the client.

## Write operations in repository

Every `create`, `update`, and `delete` method must follow this pattern:

```python
try:
    # ... operation ...
    await self.db.commit()
    return result
except Exception as e:
    await self.db.rollback()
    raise CreateException(f"Error: {e}") from e  # or UpdateException / DeleteException
```

Read methods (`get_*`, `get_all`, etc.) do not need try/catch.

## Validation — schema vs service

- **Schema** (`EntityCreate`, `EntityUpdate`): structural constraints only — types, `max_length`, `Optional`.
- **Service** `_validate()`: business rules — minimum price, maximum stock, name length, etc.

Never put business rules in the schema. If Pydantic validates it, the service never runs.

## When to ask before implementing

- Entity has FK relationships with another entity
- Unclear whether a rule belongs in schema or service
- Endpoint needs non-standard search (full-text, date ranges, multi-filter)
- Deciding between 204 vs empty `outcome`, or service vs repository for a given operation
- Adding a new external dependency to the project
- A name (field, exception, endpoint) has no obvious English equivalent in this domain
