from fastapi.testclient import TestClient

BASE = "/api/v1/products"
P1 = {"name": "Teclado", "price": 25.5, "category": "Periféricos"}
P2 = {"name": "Mouse", "price": 10}


def test_listado_vacio(client: TestClient) -> None:
    assert client.get(f"{BASE}/").json() == {"results": [], "total": 0}


def test_crud_completo_persistente(client: TestClient, auth_headers: dict[str, str]) -> None:
    r = client.post(f"{BASE}/", json=P1, headers=auth_headers)
    assert r.status_code == 201
    pid = r.json()["id"]
    assert client.get(f"{BASE}/{pid}").json()["name"] == "Teclado"          # read (público)

    r = client.put(f"{BASE}/{pid}", json={"name": "Teclado RGB", "price": 30, "category": None}, headers=auth_headers)
    assert r.status_code == 200 and r.json()["name"] == "Teclado RGB"       # update
    assert client.get(f"{BASE}/{pid}").json()["price"] == 30                # persistió

    assert client.delete(f"{BASE}/{pid}", headers=auth_headers).status_code == 204   # delete
    assert client.get(f"{BASE}/{pid}").status_code == 404


def test_busqueda_y_contrato_results(client: TestClient, auth_headers: dict[str, str]) -> None:
    client.post(f"{BASE}/", json=P1, headers=auth_headers)
    client.post(f"{BASE}/", json=P2, headers=auth_headers)
    assert client.get(f"{BASE}/").json()["total"] == 2
    body = client.get(f"{BASE}/", params={"q": "TECL"}).json()
    assert body["total"] == 1 and body["results"][0]["name"] == "Teclado"
    assert client.get(f"{BASE}/", params={"q": "perif"}).json()["total"] == 1   # por categoría
    assert client.get(f"{BASE}/", params={"q": "zzz"}).json() == {"results": [], "total": 0}
    assert client.get(f"{BASE}/", params={"q": "ab"}).status_code == 422


def test_validaciones_422(client: TestClient, auth_headers: dict[str, str]) -> None:
    assert client.post(f"{BASE}/", json={"name": "X"}, headers=auth_headers).status_code == 422
    assert client.post(f"{BASE}/", json={"name": "X", "price": -1}, headers=auth_headers).status_code == 422
    assert client.get(f"{BASE}/abc").status_code == 422
    assert client.get(f"{BASE}/0").status_code == 422


def test_no_encontrado_404(client: TestClient, auth_headers: dict[str, str]) -> None:
    assert client.get(f"{BASE}/99").status_code == 404
    assert client.put(f"{BASE}/99", json=P1, headers=auth_headers).status_code == 404
    assert client.delete(f"{BASE}/99", headers=auth_headers).status_code == 404


def test_escritura_sin_token_401(client: TestClient) -> None:
    assert client.post(f"{BASE}/", json=P1).status_code == 401
    assert client.put(f"{BASE}/1", json=P1).status_code == 401
    assert client.delete(f"{BASE}/1").status_code == 401


def test_lectura_es_publica(client: TestClient) -> None:
    assert client.get(f"{BASE}/").status_code == 200
