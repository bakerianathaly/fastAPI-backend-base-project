from datetime import datetime
from decimal import Decimal
from uuid import UUID

from app.exceptions import ProductNotFoundException, ValidationException
from app.models.product import Product, ProductUpdate
from app.repositories.product_repository import ProductRepository


class UpdateProduct:
    MIN_STOCK = 0
    MAX_STOCK = 10000
    MIN_PRICE = Decimal("0.01")

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def execute(self, product_id: UUID, data: ProductUpdate) -> Product:
        product = await self.repository.get_by_id(product_id)
        if not product:
            raise ProductNotFoundException(
                f"Product con id {product_id} no encontrado"
            )

        fields = data.model_dump(exclude_unset=True)
        self._validate(fields)

        for field, value in fields.items():
            setattr(product, field, value)
        product.updated_at = datetime.now()

        return await self.repository.update(product)

    def _validate(self, fields: dict) -> None:
        price = fields.get("price")
        if price is not None and price < self.MIN_PRICE:
            raise ValidationException(
                f"El precio debe ser mayor o igual a {self.MIN_PRICE}"
            )

        stock = fields.get("stock")
        if stock is not None:
            if stock < self.MIN_STOCK:
                raise ValidationException("El stock no puede ser negativo")
            if stock > self.MAX_STOCK:
                raise ValidationException(f"El stock no puede exceder {self.MAX_STOCK}")

        name = fields.get("name")
        if name is not None and len(name.strip()) < 3:
            raise ValidationException("El nombre debe tener al menos 3 caracteres")
