import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Column, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlmodel import Field, SQLModel


# ─── DB Model ────────────────────────────────────────────────
class Product(SQLModel, table=True):
    __tablename__ = "products"

    id: uuid.UUID = Field(
        default_factory=uuid.uuid4,
        sa_column=Column(UUID, primary_key=True),
    )
    name: str = Field(max_length=255)
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    price: Decimal = Field(max_digits=10, decimal_places=2)
    stock: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(
        default_factory=datetime.now,
        sa_column_kwargs={
            "server_default": func.now(),
            "onupdate": func.now(),
        },
        nullable=False,
    )
    created_by: Optional[uuid.UUID] = Field(default=None, sa_column=Column(UUID))
    updated_by: Optional[uuid.UUID] = Field(default=None, sa_column=Column(UUID))


# ─── API Schemas ──────────────────────────────────────────────
class ProductCreate(SQLModel):
    name: str = Field(max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(decimal_places=2)
    stock: int = Field(default=0)


class ProductUpdate(SQLModel):
    name: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(default=None, decimal_places=2)
    stock: Optional[int] = None


class ProductResponse(SQLModel):
    id: uuid.UUID
    name: str
    description: Optional[str]
    price: Decimal
    stock: int
    created_at: datetime
    updated_at: Optional[datetime]
    created_by: Optional[uuid.UUID]
    updated_by: Optional[uuid.UUID]
