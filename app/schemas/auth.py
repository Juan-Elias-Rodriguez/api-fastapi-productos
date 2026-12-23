from pydantic import BaseModel, Field


class Token(BaseModel):
    """Respuesta del login."""

    access_token: str = Field(description="JWT firmado", examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."])
    token_type: str = Field(default="bearer", description="Tipo de token", examples=["bearer"])
