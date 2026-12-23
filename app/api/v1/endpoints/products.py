from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Response, status

from app.api.deps import CurrentUser, SessionDep
from app.schemas.product import ProductCreate, ProductList, ProductResponse
from app.services import product_service

router = APIRouter()

NOT_FOUND = {404: {"description": "Producto no encontrado"}}
UNAUTHORIZED = {401: {"description": "Falta el token o es inválido/expirado"}}


@router.get("/", response_model=ProductList, summary="Listar o buscar productos (público)")
def search_products(
    session: SessionDep,
    q: Annotated[str | None, Query(min_length=3, max_length=50, description="Texto a buscar en nombre o categoría")] = None,
) -> ProductList:
    products = product_service.list_products(session, q)
    return ProductList(results=[ProductResponse.model_validate(p) for p in products], total=len(products))


@router.get("/{product_id}", response_model=ProductResponse, summary="Obtener un producto (público)", responses=NOT_FOUND)
def get_product(session: SessionDep, product_id: Annotated[int, Path(ge=1, description="ID del producto")]) -> ProductResponse:
    product = product_service.get_product(session, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return ProductResponse.model_validate(product)


@router.post(
    "/",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear un producto (protegido)",
    responses=UNAUTHORIZED,
)
def create_product(product_in: ProductCreate, session: SessionDep, _user: CurrentUser) -> ProductResponse:
    return ProductResponse.model_validate(product_service.create_product(session, product_in))


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Reemplazar un producto (protegido)",
    responses={**NOT_FOUND, **UNAUTHORIZED},
)
def update_product(
    product_in: ProductCreate,
    session: SessionDep,
    _user: CurrentUser,
    product_id: Annotated[int, Path(ge=1, description="ID del producto")],
) -> ProductResponse:
    product = product_service.get_product(session, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    return ProductResponse.model_validate(product_service.update_product(session, product, product_in))


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar un producto (protegido)",
    responses={**NOT_FOUND, **UNAUTHORIZED},
)
def delete_product(
    session: SessionDep,
    _user: CurrentUser,
    product_id: Annotated[int, Path(ge=1, description="ID del producto")],
) -> Response:
    product = product_service.get_product(session, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
    product_service.delete_product(session, product)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
