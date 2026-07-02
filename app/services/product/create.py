from decimal import Decimal

from app.exceptions import ProductAlreadyExistsException, ValidationException
from app.models.product import Product, ProductCreate
from app.repositories.product_repository import ProductRepository


class CreateProduct:
    MIN_STOCK = 0
    MAX_STOCK = 10000
    MIN_PRICE = Decimal("0.01")

    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def execute(self, product_data: ProductCreate) -> Product:
        self._validate(product_data)
        existing = await self.repository.get_by_name(product_data.name)
        if existing:
            raise ProductAlreadyExistsException(
                f"Ya existe un producto con el nombre '{product_data.name}'"
            )
        return await self.repository.create(product_data)

    def _validate(self, product_data: ProductCreate) -> None:
        if product_data.price < self.MIN_PRICE:
            raise ValidationException(
                f"El precio debe ser mayor o igual a {self.MIN_PRICE}"
            )
        if product_data.stock < self.MIN_STOCK:
            raise ValidationException("El stock no puede ser negativo")
        if product_data.stock > self.MAX_STOCK:
            raise ValidationException(f"El stock no puede exceder {self.MAX_STOCK}")
        if product_data.name and len(product_data.name.strip()) < 3:
            raise ValidationException("El nombre debe tener al menos 3 caracteres")
