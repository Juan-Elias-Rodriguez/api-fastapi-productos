"""Lógica de negocio de productos (CRUD sobre la sesión inyectada)."""
from sqlmodel import Session, or_, select

from app.models.product import Product
from app.schemas.product import ProductCreate


def create_product(session: Session, data: ProductCreate) -> Product:
    product = Product(**data.model_dump())
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


def get_product(session: Session, product_id: int) -> Product | None:
    return session.get(Product, product_id)


def list_products(session: Session, q: str | None = None) -> list[Product]:
    statement = select(Product).order_by(Product.id)
    if q:
        like = f"%{q.lower()}%"
        statement = statement.where(
            or_(Product.name.ilike(like), Product.category.ilike(like))  # type: ignore[union-attr]
        )
    return list(session.exec(statement).all())


def update_product(session: Session, product: Product, data: ProductCreate) -> Product:
    for field, value in data.model_dump().items():
        setattr(product, field, value)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


def delete_product(session: Session, product: Product) -> None:
    session.delete(product)
    session.commit()
