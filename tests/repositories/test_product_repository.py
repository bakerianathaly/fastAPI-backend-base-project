from decimal import Decimal
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import CreateException, DeleteException, UpdateException
from app.models.product import ProductCreate
from app.repositories.product_repository import ProductRepository


class TestProductRepository:
    async def test_create_product(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        product = await repo.create(product_data)

        assert product.name == product_data.name
        assert product.description == product_data.description
        assert product.price == product_data.price
        assert product.stock == product_data.stock
        assert product.id is not None

    async def test_get_by_id_existing(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        created = await repo.create(product_data)

        product = await repo.get_by_id(created.id)

        assert product is not None
        assert product.id == created.id
        assert product.name == product_data.name

    async def test_get_by_id_not_found(self, repo: ProductRepository):
        product = await repo.get_by_id(uuid4())

        assert product is None

    async def test_get_by_name_existing(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        await repo.create(product_data)

        product = await repo.get_by_name(product_data.name)

        assert product is not None
        assert product.name == product_data.name

    async def test_get_by_name_not_found(self, repo: ProductRepository):
        product = await repo.get_by_name("Nonexistent Product")

        assert product is None

    async def test_get_all_empty(self, repo: ProductRepository):
        products = await repo.get_all()

        assert products == []

    async def test_get_all_with_data(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        await repo.create(product_data)

        products = await repo.get_all()

        assert len(products) == 1
        assert products[0].name == product_data.name

    async def test_get_all_with_pagination(self, repo: ProductRepository):
        for i in range(5):
            await repo.create(ProductCreate(name=f"Product {i}", price=Decimal("10.00"), stock=1))

        products = await repo.get_all(skip=0, limit=3)

        assert len(products) == 3

    async def test_get_all_with_skip(self, repo: ProductRepository):
        for i in range(5):
            await repo.create(ProductCreate(name=f"Product {i}", price=Decimal("10.00"), stock=1))

        products = await repo.get_all(skip=2, limit=10)

        assert len(products) == 3

    async def test_get_low_stock(self, repo: ProductRepository):
        await repo.create(ProductCreate(name="High stock", price=Decimal("10.00"), stock=50))
        await repo.create(ProductCreate(name="Low stock", price=Decimal("10.00"), stock=3))

        products = await repo.get_low_stock(threshold=10)

        assert len(products) == 1
        assert products[0].name == "Low stock"

    async def test_update_product(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        product = await repo.create(product_data)
        product.name = "Updated Name"

        updated = await repo.update(product)

        assert updated.name == "Updated Name"

    async def test_delete_existing(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        created = await repo.create(product_data)

        result = await repo.delete(created.id)

        assert result is True
        assert await repo.get_by_id(created.id) is None

    async def test_delete_not_found(self, repo: ProductRepository):
        result = await repo.delete(uuid4())

        assert result is False

    async def test_create_raises_create_exception_on_db_error(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        with patch.object(repo.db, "commit", new_callable=AsyncMock, side_effect=SQLAlchemyError("db error")):
            with pytest.raises(CreateException):
                await repo.create(product_data)

    async def test_update_raises_update_exception_on_db_error(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        product = await repo.create(product_data)
        product.name = "Updated Name"

        with patch.object(repo.db, "commit", new_callable=AsyncMock, side_effect=SQLAlchemyError("db error")):
            with pytest.raises(UpdateException):
                await repo.update(product)

    async def test_delete_raises_delete_exception_on_db_error(
        self,
        repo: ProductRepository,
        product_data: ProductCreate,
    ):
        product = await repo.create(product_data)

        with patch.object(repo.db, "commit", new_callable=AsyncMock, side_effect=SQLAlchemyError("db error")):
            with pytest.raises(DeleteException):
                await repo.delete(product.id)
