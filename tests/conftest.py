import os

# Variables de entorno de PRUEBA, definidas antes de importar la app.
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "clave-solo-para-tests-no-usar-en-produccion")

from collections.abc import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402
from sqlmodel import Session, SQLModel, create_engine  # noqa: E402

from app import models  # noqa: E402,F401
from app.db.session import get_session  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(name="session")
def session_fixture() -> Iterator[Session]:
    """BD SQLite en memoria, limpia para cada test."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


USER = {"username": "juan", "email": "juan@example.com", "password": "ClaveSegura123"}


@pytest.fixture(name="auth_headers")
def auth_headers_fixture(client: TestClient) -> dict[str, str]:
    client.post("/api/v1/users/", json=USER)
    r = client.post("/api/v1/auth/token", data={"username": USER["username"], "password": USER["password"]})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
