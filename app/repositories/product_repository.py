from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import CreateException, DeleteException, UpdateException
from app.models.product import Product, ProductCreate


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, product_data: ProductCreate) -> Product:
        try:
            product = Product(**product_data.model_dump())
            self.db.add(product)
            await self.db.commit()
            await self.db.refresh(product)
            return product
        except Exception as e:
            await self.db.rollback()
            raise CreateException(f"Error al crear el producto: {e}") from e

    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        return await self.db.get(Product, product_id)

    async def get_by_name(self, name: str) -> Optional[Product]:
        result = await self.db.execute(
            select(Product).where(Product.name.ilike(name))
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Product]:
        result = await self.db.execute(select(Product).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def get_total(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(Product))
        return result.scalar_one()

    async def get_low_stock(
        self, threshold: int = 10, skip: int = 0, limit: int = 100
    ) -> list[Product]:
        result = await self.db.execute(
            select(Product)
            .where(Product.stock <= threshold)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def update(self, product: Product) -> Product:
        try:
            self.db.add(product)
            await self.db.commit()
            await self.db.refresh(product)
            return product
        except Exception as e:
            await self.db.rollback()
            raise UpdateException(f"Error al actualizar el producto: {e}") from e

    async def delete(self, product_id: UUID) -> bool:
        try:
            product = await self.get_by_id(product_id)
            if not product:
                return False
            await self.db.delete(product)
            await self.db.commit()
            return True
        except Exception as e:
            await self.db.rollback()
            raise DeleteException(f"Error al eliminar el producto: {e}") from e
