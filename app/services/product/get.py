from typing import Optional
from uuid import UUID

from app.exceptions import ValidationException
from app.models.product import Product
from app.repositories.product_repository import ProductRepository


class GetProduct:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Product]:
        self._validate_pagination(skip, limit)
        return await self.repository.get_all(skip, limit)

    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        return await self.repository.get_by_id(product_id)

    async def search_by_name(self, name: str) -> Optional[Product]:
        return await self.repository.get_by_name(name)

    async def low_stock(
        self, threshold: int = 10, skip: int = 0, limit: int = 100
    ) -> list[Product]:
        self._validate_pagination(skip, limit)
        return await self.repository.get_low_stock(threshold, skip, limit)

    def _validate_pagination(self, skip: int, limit: int) -> None:
        if skip < 0:
            raise ValidationException("El parámetro skip no puede ser negativo")
        if limit < 1:
            raise ValidationException("El límite debe ser al menos 1")
        if limit > 1000:
            raise ValidationException("El límite no puede exceder 1000")
