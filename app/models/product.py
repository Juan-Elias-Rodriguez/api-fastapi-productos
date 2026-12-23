from sqlmodel import Field, SQLModel


class Product(SQLModel, table=True):
    """Tabla `product`."""

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, nullable=False)
    price: float = Field(nullable=False)
    category: str | None = Field(default=None, index=True)
