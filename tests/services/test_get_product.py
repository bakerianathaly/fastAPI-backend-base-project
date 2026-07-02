from decimal import Decimal
from uuid import uuid4

import pytest

from app.exceptions import ValidationException
from app.models.product import ProductCreate
from app.services.product.product_service import ProductService


class TestGetProduct:
    async def test_list_products_empty(self, service: ProductService):
        products = await service.get.get_all()

        assert products == []

    async def test_list_products_with_data(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        await service.create.execute(product_data)

        products = await service.get.get_all()

        assert len(products) == 1
        assert products[0].name == product_data.name

    async def test_list_products_with_pagination(self, service: ProductService):
        for i in range(5):
            await service.create.execute(
                ProductCreate(name=f"Product {i}", price=Decimal("10.00"), stock=1)
            )

        products = await service.get.get_all(skip=0, limit=3)

        assert len(products) == 3

    async def test_list_products_invalid_negative_skip(self, service: ProductService):
        with pytest.raises(ValidationException) as exc:
            await service.get.get_all(skip=-1)

        assert "skip" in str(exc.value).lower()

    async def test_list_products_invalid_zero_limit(self, service: ProductService):
        with pytest.raises(ValidationException) as exc:
            await service.get.get_all(limit=0)

        assert "límite" in str(exc.value).lower()

    async def test_list_products_invalid_limit_over_1000(self, service: ProductService):
        with pytest.raises(ValidationException) as exc:
            await service.get.get_all(limit=1001)

        assert "límite" in str(exc.value).lower()

    async def test_get_by_id_existing(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        product = await service.get.get_by_id(created.id)

        assert product is not None
        assert product.id == created.id
        assert product.name == product_data.name

    async def test_get_by_id_not_found(self, service: ProductService):
        product = await service.get.get_by_id(uuid4())

        assert product is None

    async def test_search_by_name_existing(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        await service.create.execute(product_data)

        product = await service.get.search_by_name(product_data.name)

        assert product is not None
        assert product.name == product_data.name

    async def test_low_stock(self, service: ProductService):
        await service.create.execute(
            ProductCreate(name="High stock", price=Decimal("10.00"), stock=100)
        )
        await service.create.execute(
            ProductCreate(name="Low stock", price=Decimal("10.00"), stock=2)
        )

        products = await service.get.low_stock(threshold=10)

        assert len(products) == 1
        assert products[0].name == "Low stock"
