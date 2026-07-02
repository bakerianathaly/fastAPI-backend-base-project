from app.repositories.product_repository import ProductRepository
from app.services.product.create import CreateProduct
from app.services.product.delete import DeleteProduct
from app.services.product.get import GetProduct
from app.services.product.update import UpdateProduct


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.create = CreateProduct(repository)
        self.get = GetProduct(repository)
        self.update = UpdateProduct(repository)
        self.delete = DeleteProduct(repository)
