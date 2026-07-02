import pytest
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel

from app.models.product import ProductCreate
from app.repositories.product_repository import ProductRepository
from app.services.product.product_service import ProductService


@pytest.fixture(name="db_session")
async def db_session_fixture():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)
    await engine.dispose()


@pytest.fixture(name="repo")
def repo_fixture(db_session: AsyncSession):
    return ProductRepository(db_session)


@pytest.fixture(name="service")
def service_fixture(repo: ProductRepository):
    return ProductService(repo)


@pytest.fixture(name="product_data")
def product_data_fixture():
    return ProductCreate(
        name="Product Test",
        description="Test description",
        price=100.50,
        stock=10,
    )
