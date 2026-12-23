from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    """Tabla `user`. Nunca se expone directamente: la API responde con schemas."""

    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str = Field(nullable=False)
    is_active: bool = Field(default=True)
