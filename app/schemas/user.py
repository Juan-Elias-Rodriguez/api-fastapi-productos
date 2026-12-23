from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    """Datos que envía el cliente para registrarse."""

    username: str = Field(min_length=3, max_length=50, description="Nombre de usuario único", examples=["juan"])
    email: str = Field(
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Email único del usuario", examples=["juan@example.com"]
    )
    password: str = Field(min_length=8, max_length=72, description="Contraseña (mínimo 8 caracteres)", examples=["ClaveSegura123"])


class UserResponse(BaseModel):
    """Datos públicos del usuario. Nunca incluye la contraseña."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="ID del usuario", examples=[1])
    username: str = Field(description="Nombre de usuario", examples=["juan"])
    email: str = Field(description="Email del usuario", examples=["juan@example.com"])
    is_active: bool = Field(description="Si la cuenta está activa", examples=[True])
