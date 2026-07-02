from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.api.deps import ProductDeps
from app.exceptions import (
    CreateException,
    DeleteException,
    ProductAlreadyExistsException,
    ProductNotFoundException,
    UpdateException,
    ValidationException,
)
from app.models.api_response import APIResponse
from app.models.product import ProductCreate, ProductResponse, ProductUpdate
from app.services.product.product_service import ProductService

router = APIRouter(prefix="/productos", tags=["productos"])


@router.post(
    "/",
    response_model=APIResponse[ProductResponse],
    status_code=status.HTTP_201_CREATED,
)
async def create_product(
    product: ProductCreate,
    service: ProductService = Depends(ProductDeps.get_service),
) -> APIResponse[ProductResponse]:
    try:
        result = await service.create.execute(product)
        return APIResponse(success=True, message="Producto creado exitosamente", outcome=[result])
    except ProductAlreadyExistsException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except CreateException as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=APIResponse[ProductResponse])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    service: ProductService = Depends(ProductDeps.get_service),
) -> APIResponse[ProductResponse]:
    try:
        products = await service.get.get_all(skip, limit)
        return APIResponse(
            success=True,
            message="Lista de productos" if products else "No hay productos registrados",
            outcome=products,
        )
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/buscar", response_model=APIResponse[ProductResponse])
async def search_product(
    name: str,
    service: ProductService = Depends(ProductDeps.get_service),
) -> Response | APIResponse[ProductResponse]:
    product = await service.get.search_by_name(name)
    if not product:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return APIResponse(success=True, message="Producto encontrado", outcome=[product])


@router.get("/bajo-stock", response_model=APIResponse[ProductResponse])
async def low_stock_products(
    threshold: int = 10,
    skip: int = 0,
    limit: int = 100,
    service: ProductService = Depends(ProductDeps.get_service),
) -> APIResponse[ProductResponse]:
    try:
        products = await service.get.low_stock(threshold, skip, limit)
        return APIResponse(
            success=True,
            message=f"Productos con stock <= {threshold}",
            outcome=products,
        )
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{product_id}", response_model=APIResponse[ProductResponse])
async def get_product(
    product_id: UUID,
    service: ProductService = Depends(ProductDeps.get_service),
) -> Response | APIResponse[ProductResponse]:
    product = await service.get.get_by_id(product_id)
    if not product:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    return APIResponse(success=True, message="Producto encontrado", outcome=[product])


@router.put("/{product_id}", response_model=APIResponse[ProductResponse])
async def update_product(
    product_id: UUID,
    data: ProductUpdate,
    service: ProductService = Depends(ProductDeps.get_service),
) -> Response | APIResponse[ProductResponse]:
    try:
        product = await service.update.execute(product_id, data)
        return APIResponse(success=True, message="Producto actualizado", outcome=[product])
    except ProductNotFoundException:
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except ValidationException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except UpdateException as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{product_id}", response_model=APIResponse[ProductResponse])
async def delete_product(
    product_id: UUID,
    service: ProductService = Depends(ProductDeps.get_service),
) -> Response | APIResponse[ProductResponse]:
    try:
        deleted = await service.delete.execute(product_id)
        if not deleted:
            return Response(status_code=status.HTTP_204_NO_CONTENT)
        return APIResponse(success=True, message="Producto eliminado", outcome=[])
    except DeleteException as e:
        raise HTTPException(status_code=400, detail=str(e))
