from decimal import Decimal
from uuid import uuid4

import pytest

from app.exceptions import ProductNotFoundException, ValidationException
from app.models.product import ProductCreate, ProductUpdate
from app.services.product.product_service import ProductService


class TestUpdateProduct:
    async def test_update_name(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        updated = await service.update.execute(
            created.id,
            ProductUpdate(name="New Name"),
        )

        assert updated.name == "New Name"
        assert updated.price == created.price

    async def test_update_price(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        updated = await service.update.execute(
            created.id,
            ProductUpdate(price=Decimal("250.00")),
        )

        assert updated.price == Decimal("250.00")
        assert updated.name == created.name

    async def test_update_stock(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        updated = await service.update.execute(
            created.id,
            ProductUpdate(stock=50),
        )

        assert updated.stock == 50

    async def test_update_product_not_found(self, service: ProductService):
        with pytest.raises(ProductNotFoundException):
            await service.update.execute(
                uuid4(),
                ProductUpdate(name="New Name"),
            )

    async def test_update_negative_price(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        with pytest.raises(ValidationException) as exc:
            await service.update.execute(
                created.id,
                ProductUpdate(price=Decimal("-10.00")),
            )

        assert "precio" in str(exc.value).lower()

    async def test_update_negative_stock(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        with pytest.raises(ValidationException) as exc:
            await service.update.execute(
                created.id,
                ProductUpdate(stock=-5),
            )

        assert "stock" in str(exc.value).lower()

    async def test_update_name_too_short(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        with pytest.raises(ValidationException) as exc:
            await service.update.execute(
                created.id,
                ProductUpdate(name="AB"),
            )

        assert "nombre" in str(exc.value).lower()
