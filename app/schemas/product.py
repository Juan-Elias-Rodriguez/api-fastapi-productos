from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    name: str = Field(min_length=1, max_length=100, description="Nombre del producto", examples=["Teclado mecánico"])
    price: float = Field(gt=0, description="Precio (mayor que 0)", examples=[49.99])
    category: str | None = Field(default=None, max_length=50, description="Categoría opcional", examples=["Periféricos"])


class ProductCreate(ProductBase):
    """Cuerpo para crear o reemplazar un producto."""


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="ID del producto", examples=[1])


class ProductList(BaseModel):
    """Contrato de respuesta consistente para listados y búsquedas."""

    results: list[ProductResponse] = Field(description="Productos encontrados")
    total: int = Field(description="Cantidad de resultados devueltos", examples=[1])
