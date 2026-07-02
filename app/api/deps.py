from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.sessions import get_db
from app.repositories.product_repository import ProductRepository
from app.services.product.product_service import ProductService


class ProductDeps:
    @staticmethod
    def get_repository(db: AsyncSession = Depends(get_db)) -> ProductRepository:
        return ProductRepository(db)

    @staticmethod
    def get_service(
        repo: ProductRepository = Depends(get_repository),
    ) -> ProductService:
        return ProductService(repo)
