from uuid import UUID

from app.repositories.product_repository import ProductRepository


class DeleteProduct:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def execute(self, producto_id: UUID) -> bool:
        return await self.repository.delete(producto_id)
