# API de Productos — FastAPI + SQLModel + JWT + Docker Compose

Proyecto final del programa de APIs con FastAPI (Coderhouse). API REST con persistencia en PostgreSQL (SQLModel), autenticación OAuth2 con JWT, documentación automática en Swagger UI y despliegue local con un solo comando.

## 1. Arquitectura

```
app/
├── main.py                 # Crea la app, registra el router y crea las tablas al arrancar
├── core/
│   ├── config.py           # Settings (pydantic-settings): lee .env, sin credenciales hardcodeadas
│   └── security.py         # Hash bcrypt de contraseñas y creación/validación de JWT
├── db/session.py           # Engine de SQLModel y dependencia get_session (una sesión por petición)
├── models/                 # Tablas de la base de datos (User, Product)
├── schemas/                # Modelos Pydantic de entrada/salida, con descripciones y ejemplos
├── services/               # Lógica de negocio y CRUD (sin nada de HTTP)
└── api/
    ├── deps.py             # Dependencias: SessionDep y get_current_user (autenticación JWT)
    └── v1/
        ├── api.py          # Une los routers bajo /api/v1
        └── endpoints/      # Routers finos: auth.py, users.py, products.py
tests/                      # Pruebas de integración con pytest (BD SQLite en memoria)
```

**Cómo se conectan las capas:** el *router* recibe la petición HTTP y valida la entrada con un *schema*; llama a un *service* que ejecuta la lógica y accede a la base mediante la `Session` de SQLModel inyectada con `Depends(get_session)`; el service trabaja con *models* (tablas) y el router devuelve un *schema* de respuesta, de modo que el cliente nunca ve `hashed_password`. Los endpoints protegidos agregan la dependencia `CurrentUser`, que valida el JWT (firma y expiración) antes de ejecutar la función.

```
Cliente ──HTTP──▶ Router ──▶ Service ──▶ Session (SQLModel) ──▶ PostgreSQL
                   │  ▲
         schemas ◀─┘  └─ Depends(get_current_user) valida el JWT
```

## 2. Guía de inicio rápido (Docker Compose)

Requisitos: Docker y Docker Compose.

```bash
git clone https://github.com/Juan-Elias-Rodriguez/api-fastapi-productos.git
cd api-fastapi-productos
cp .env.example .env        # editá las contraseñas y generá una SECRET_KEY propia
docker compose up --build
```

- API: http://localhost:8000
- Documentación Swagger UI: http://localhost:8000/docs
- La API se conecta a PostgreSQL por el nombre del servicio (`db`), no por `localhost`. Compose espera a que la base esté saludable (`healthcheck` + `depends_on`) y los datos persisten en el volumen `postgres_data`.

Generar una `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Variables de entorno (`.env.example`)

| Variable | Obligatoria | Descripción |
|---|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | Sí | Credenciales de PostgreSQL |
| `DATABASE_URL` | Sí | URL de conexión (host = `db`) |
| `SECRET_KEY` | Sí | Clave para firmar los JWT |
| `ALGORITHM` | No (`HS256`) | Algoritmo de firma |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No (`30`) | Vida del token en minutos |

Si falta `DATABASE_URL` o `SECRET_KEY`, la app no arranca (error de validación de pydantic-settings).

## 3. Endpoints

| Método | Ruta | Acceso | Descripción |
|---|---|---|---|
| POST | `/api/v1/users/` | Público | Registrar usuario (201, 409 si existe) |
| POST | `/api/v1/auth/token` | Público | Login (form `username`/`password`) → JWT |
| GET | `/api/v1/users/me` | **Protegido** | Usuario autenticado |
| GET | `/api/v1/products/` | Público | Listar/buscar (`?q=`, mínimo 3 caracteres) → `{"results": [...], "total": n}` |
| GET | `/api/v1/products/{id}` | Público | Obtener un producto (404 si no existe) |
| POST | `/api/v1/products/` | **Protegido** | Crear producto (201) |
| PUT | `/api/v1/products/{id}` | **Protegido** | Reemplazar producto |
| DELETE | `/api/v1/products/{id}` | **Protegido** | Eliminar producto (204) |
| GET | `/health` | Público | Estado del servicio |

Flujo de uso:

```bash
# 1) Registrarse
curl -X POST http://localhost:8000/api/v1/users/ -H "Content-Type: application/json" \
  -d '{"username":"juan","email":"juan@example.com","password":"ClaveSegura123"}'

# 2) Login: devuelve {"access_token": "...", "token_type": "bearer"}
curl -X POST http://localhost:8000/api/v1/auth/token -d "username=juan&password=ClaveSegura123"

# 3) Usar el token en un endpoint protegido
curl -X POST http://localhost:8000/api/v1/products/ \
  -H "Authorization: Bearer <TOKEN>" -H "Content-Type: application/json" \
  -d '{"name":"Teclado","price":25.5,"category":"Periféricos"}'
```

## 4. Seguridad: evidencia del endpoint protegido

`GET /api/v1/users/me` (igual que POST/PUT/DELETE de productos) exige `Authorization: Bearer <token>`. Sin token, la respuesta real es:

```
HTTP/1.1 401 Unauthorized
www-authenticate: Bearer

{"detail":"Not authenticated"}
```

Con un token inválido o expirado, la API responde 401 con `{"detail": "Token inválido o expirado"}`. El token expira según `ACCESS_TOKEN_EXPIRE_MINUTES` (claim `exp` del JWT); hay un test que genera un token ya vencido y verifica el 401.

## 5. Evidencia de pruebas

Instalación y ejecución:

```bash
pip install -r requirements-dev.txt
pytest
```

Salida real de la ejecución (todos los tests en verde):

```
============================= test session starts ==============================
testpaths: tests
collecting ... collected 17 items

tests/test_auth.py::test_register_ok_no_expone_password PASSED           [  5%]
tests/test_auth.py::test_register_duplicado_409 PASSED                   [ 11%]
tests/test_auth.py::test_register_validaciones_422 PASSED                [ 17%]
tests/test_auth.py::test_login_ok_emite_token PASSED                     [ 23%]
tests/test_auth.py::test_login_credenciales_incorrectas_401 PASSED       [ 29%]
tests/test_auth.py::test_endpoint_protegido_sin_token_401 PASSED         [ 35%]
tests/test_auth.py::test_endpoint_protegido_con_token_ok PASSED          [ 41%]
tests/test_auth.py::test_token_invalido_401 PASSED                       [ 47%]
tests/test_auth.py::test_token_expirado_401 PASSED                       [ 52%]
tests/test_auth.py::test_token_de_usuario_inexistente_401 PASSED         [ 58%]
tests/test_products.py::test_listado_vacio PASSED                        [ 64%]
tests/test_products.py::test_crud_completo_persistente PASSED            [ 70%]
tests/test_products.py::test_busqueda_y_contrato_results PASSED          [ 76%]
tests/test_products.py::test_validaciones_422 PASSED                     [ 82%]
tests/test_products.py::test_no_encontrado_404 PASSED                    [ 88%]
tests/test_products.py::test_escritura_sin_token_401 PASSED              [ 94%]
tests/test_products.py::test_lectura_es_publica PASSED                   [100%]

============================== 17 passed in 4.44s ==============================
```

Las pruebas son de integración: usan `TestClient`, la sesión inyectada se reemplaza por una base SQLite en memoria (`dependency_overrides`) y cubren CRUD completo con persistencia, registro y login, validaciones 422, 404, 409, endpoints protegidos sin token, token inválido y token expirado.

## 6. Verificaciones realizadas

- **pytest:** 17 tests en verde (salida pegada en la sección 5).
- **Docker Compose (Windows, Docker Desktop 29.10, WSL 2):** `docker compose up --build -d` con el `.env` generado a partir de `.env.example`. La API y PostgreSQL arrancaron sin errores y el estado real fue:

```
NAME                                 IMAGE                              SERVICE   STATUS
api-fastapi-productos-prueba-api-1   api-fastapi-productos-prueba-api   api       Up
api-fastapi-productos-prueba-db-1    postgres:15                        db        Up (healthy)
```

- Sobre los contenedores levantados se comprobó: `GET /health` → `{"status":"ok"}`, `GET /docs` → 200, `GET /api/v1/users/me` sin token → 401 `{"detail":"Not authenticated"}`, registro, login (token `bearer`), `GET /users/me` con token → 200, creación de un producto con token y listado público.
- **Persistencia:** se ejecutó `docker compose down` (sin borrar el volumen) y `docker compose up -d`; tras el reinicio el producto creado seguía en la base (`{"results":[{"name":"Teclado","price":25.5,"category":"Perifericos","id":1}],"total":1}`).
- Además, la API se probó contra un PostgreSQL 16 local y se consultaron las filas directamente en la base: la contraseña se guarda como hash bcrypt, nunca en texto plano.

## 7. Calidad de código

- Python 3.12 con tipos modernos (`str | None`, `list[...]`, `Annotated`) y nombres según PEP 8.
- Sin credenciales hardcodeadas: todo sale de `.env` / variables de entorno; `.env` está en `.gitignore`.
- Schemas con `description` y `examples` para que Swagger UI (`/docs`) sea autoexplicativo; los endpoints documentan sus códigos de respuesta (401, 404, 409).
- Contraseñas con bcrypt; JWT firmado con PyJWT.

## Uso de IA

Este proyecto se desarrolló con la asistencia de Claude (Anthropic) como apoyo de programación y documentación; las salidas de tests y respuestas pegadas arriba son resultados reales de ejecución.
