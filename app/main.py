from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.v1.api import api_router
from app.db.session import create_db_and_tables


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    create_db_and_tables()  # reintenta si la base todavía está arrancando
    yield


app = FastAPI(
    title="API de Productos",
    description="API REST con FastAPI, SQLModel, autenticación JWT y Docker Compose.",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["Sistema"], summary="Estado del servicio")
def health() -> dict[str, str]:
    return {"status": "ok"}
