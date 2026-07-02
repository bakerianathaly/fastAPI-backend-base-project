from decimal import Decimal

import pytest

from app.exceptions import ProductAlreadyExistsException, ValidationException
from app.models.product import ProductCreate
from app.services.product.product_service import ProductService


class TestCreateProduct:
    async def test_create_product_success(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        product = await service.create.execute(product_data)

        assert product.name == product_data.name
        assert product.description == product_data.description
        assert product.price == product_data.price
        assert product.stock == product_data.stock
        assert product.id is not None

    async def test_create_product_duplicate(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        await service.create.execute(product_data)

        with pytest.raises(ProductAlreadyExistsException):
            await service.create.execute(product_data)

    async def test_create_product_negative_price(self, service: ProductService):
        data = ProductCreate(name="Product Test", price=Decimal("-5.00"), stock=10)

        with pytest.raises(ValidationException) as exc:
            await service.create.execute(data)

        assert "precio" in str(exc.value).lower()

    async def test_create_product_zero_price(self, service: ProductService):
        data = ProductCreate(name="Product Test", price=Decimal("0.00"), stock=10)

        with pytest.raises(ValidationException) as exc:
            await service.create.execute(data)

        assert "precio" in str(exc.value).lower()

    async def test_create_product_negative_stock(self, service: ProductService):
        data = ProductCreate(name="Product Test", price=Decimal("100.00"), stock=-5)

        with pytest.raises(ValidationException) as exc:
            await service.create.execute(data)

        assert "stock" in str(exc.value).lower()

    async def test_create_product_stock_over_10000(self, service: ProductService):
        data = ProductCreate(name="Product Test", price=Decimal("100.00"), stock=10001)

        with pytest.raises(ValidationException) as exc:
            await service.create.execute(data)

        assert "stock" in str(exc.value).lower()

    async def test_create_product_name_too_short(self, service: ProductService):
        data = ProductCreate(name="  AB  ", price=Decimal("100.00"), stock=10)

        with pytest.raises(ValidationException) as exc:
            await service.create.execute(data)

        assert "nombre" in str(exc.value).lower()

    async def test_create_product_without_description(self, service: ProductService):
        data = ProductCreate(name="Product No Desc", price=Decimal("50.00"), stock=5)

        product = await service.create.execute(data)

        assert product.name == "Product No Desc"
        assert product.description is None
