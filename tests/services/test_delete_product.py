from uuid import uuid4

from app.models.product import ProductCreate
from app.services.product.product_service import ProductService


class TestDeleteProduct:
    async def test_delete_existing_product(
        self,
        service: ProductService,
        product_data: ProductCreate,
    ):
        created = await service.create.execute(product_data)

        result = await service.delete.execute(created.id)

        assert result is True
        assert await service.get.get_by_id(created.id) is None

    async def test_delete_product_not_found(self, service: ProductService):
        result = await service.delete.execute(uuid4())

        assert result is False
