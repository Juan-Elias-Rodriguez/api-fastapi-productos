"""Engine de SQLModel y dependencia que inyecta una sesión por petición."""
import logging
import time
from collections.abc import Iterator

from sqlalchemy.exc import OperationalError
from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings

logger = logging.getLogger(__name__)

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)


def create_db_and_tables(retries: int = 10, delay: float = 2.0) -> None:
    """Crea las tablas. Reintenta por si la base todavía está arrancando."""
    from app import models  # noqa: F401  (registra las tablas en el metadata)

    for attempt in range(1, retries + 1):
        try:
            SQLModel.metadata.create_all(engine)
            return
        except OperationalError:
            logger.warning("Base de datos no disponible (intento %s/%s)", attempt, retries)
            if attempt == retries:
                raise
            time.sleep(delay)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session
