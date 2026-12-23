from datetime import timedelta

from fastapi.testclient import TestClient

from app.core.security import create_access_token
from tests.conftest import USER

BASE = "/api/v1"


def test_register_ok_no_expone_password(client: TestClient) -> None:
    r = client.post(f"{BASE}/users/", json=USER)
    assert r.status_code == 201
    body = r.json()
    assert body["username"] == "juan" and body["is_active"] is True
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicado_409(client: TestClient) -> None:
    client.post(f"{BASE}/users/", json=USER)
    assert client.post(f"{BASE}/users/", json=USER).status_code == 409


def test_register_validaciones_422(client: TestClient) -> None:
    assert client.post(f"{BASE}/users/", json={**USER, "password": "corta"}).status_code == 422
    assert client.post(f"{BASE}/users/", json={**USER, "email": "no-es-email"}).status_code == 422


def test_login_ok_emite_token(client: TestClient) -> None:
    client.post(f"{BASE}/users/", json=USER)
    r = client.post(f"{BASE}/auth/token", data={"username": "juan", "password": USER["password"]})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer" and r.json()["access_token"]


def test_login_credenciales_incorrectas_401(client: TestClient) -> None:
    client.post(f"{BASE}/users/", json=USER)
    r = client.post(f"{BASE}/auth/token", data={"username": "juan", "password": "otra-clave-mala"})
    assert r.status_code == 401
    assert client.post(f"{BASE}/auth/token", data={"username": "nadie", "password": "xxxxxxxx"}).status_code == 401


def test_endpoint_protegido_sin_token_401(client: TestClient) -> None:
    r = client.get(f"{BASE}/users/me")
    assert r.status_code == 401
    assert r.json() == {"detail": "Not authenticated"}


def test_endpoint_protegido_con_token_ok(client: TestClient, auth_headers: dict[str, str]) -> None:
    r = client.get(f"{BASE}/users/me", headers=auth_headers)
    assert r.status_code == 200 and r.json()["username"] == "juan"


def test_token_invalido_401(client: TestClient) -> None:
    r = client.get(f"{BASE}/users/me", headers={"Authorization": "Bearer esto.no.es.un.jwt"})
    assert r.status_code == 401


def test_token_expirado_401(client: TestClient) -> None:
    client.post(f"{BASE}/users/", json=USER)
    expirado = create_access_token("juan", expires_delta=timedelta(seconds=-5))
    r = client.get(f"{BASE}/users/me", headers={"Authorization": f"Bearer {expirado}"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Token inválido o expirado"


def test_token_de_usuario_inexistente_401(client: TestClient) -> None:
    token = create_access_token("fantasma")
    r = client.get(f"{BASE}/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
