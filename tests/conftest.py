import pytest
import pytest_asyncio
from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

from app.models.product import ProductCreate
from app.repositories.product_repository import ProductRepository
from app.services.product.product_service import ProductService
from shared.config import SCHEMA_NAME, TEST_DATABASE_URL

async_test_url = TEST_DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")


@pytest_asyncio.fixture(loop_scope="function", scope="function")
async def db_engine() -> AsyncGenerator[AsyncEngine, None]:
    engine = create_async_engine(async_test_url, pool_pre_ping=True)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    try:
        yield engine
    finally:
        await engine.dispose()


@pytest_asyncio.fixture(loop_scope="function", scope="function")
async def db_session(db_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    async_session = async_sessionmaker(
        db_engine, autocommit=False, autoflush=False, expire_on_commit=False
    )
    async with async_session() as session:
        try:
            yield session
        finally:
            stmt = text(f"""
                DO $$
                    DECLARE t text;
                    BEGIN
                        FOR t IN (
                            SELECT tablename FROM pg_tables
                            WHERE schemaname = '{SCHEMA_NAME}' AND tablename != 'alembic_version'
                        ) LOOP
                            EXECUTE 'TRUNCATE TABLE ' || t || ' RESTART IDENTITY CASCADE;';
                        END LOOP;
                    END $$;
            """)
            await session.execute(stmt)
            await session.commit()


@pytest.fixture(name="repo")
def repo_fixture(db_session: AsyncSession) -> ProductRepository:
    return ProductRepository(db_session)


@pytest.fixture(name="service")
def service_fixture(repo: ProductRepository) -> ProductService:
    return ProductService(repo)


@pytest.fixture(name="product_data")
def product_data_fixture() -> ProductCreate:
    return ProductCreate(
        name="Product Test",
        description="Test description",
        price=100.50,
        stock=10,
    )
