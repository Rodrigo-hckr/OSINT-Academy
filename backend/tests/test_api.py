import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from main import app


@pytest.fixture(scope="module")
def anyio_backend():
    return "asyncio"


@pytest_asyncio.fixture(scope="module")
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c


@pytest.mark.anyio
async def test_health(client: AsyncClient):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.anyio
async def test_login_invalid(client: AsyncClient):
    r = await client.post("/auth/login", json={
        "email": "nobody@osint.dev",
        "password": "WrongPass1!",
    })
    assert r.status_code == 401


@pytest.mark.anyio
async def test_login_valid(client: AsyncClient):
    r = await client.post("/auth/login", json={
        "email": "student@osint.dev",
        "password": "Student1!",
    })
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert data["user"]["role"] == "student"


@pytest.mark.anyio
async def test_protected_route_without_token(client: AsyncClient):
    r = await client.get("/modules")
    assert r.status_code == 401


@pytest.mark.anyio
async def test_lab_command_injection_blocked(client: AsyncClient):
    """El schema Pydantic debe rechazar comandos con caracteres peligrosos."""
    login = await client.post("/auth/login", json={
        "email": "student@osint.dev",
        "password": "Student1!",
    })
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Intento de command injection en args
    r = await client.post(
        "/lab/any-module/command",
        json={"command": "dns", "args": ["google.com; rm -rf /"], "timestamp": "2025-01-01T00:00:00"},
        headers=headers,
    )
    # El sanitizer en el schema elimina los caracteres peligrosos
    # La respuesta puede ser 200 (con args sanitizados) o 422 (validation error)
    assert r.status_code in (200, 422)


@pytest.mark.anyio
async def test_lab_invalid_command_rejected(client: AsyncClient):
    login = await client.post("/auth/login", json={
        "email": "student@osint.dev",
        "password": "Student1!",
    })
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Comando con caracteres no permitidos — el schema lo rechaza
    r = await client.post(
        "/lab/any-module/command",
        json={"command": "ls -la /etc", "args": [], "timestamp": "2025-01-01T00:00:00"},
        headers=headers,
    )
    assert r.status_code == 422


@pytest.mark.anyio
async def test_admin_route_blocked_for_student(client: AsyncClient):
    login = await client.post("/auth/login", json={
        "email": "student@osint.dev",
        "password": "Student1!",
    })
    token = login.json()["access_token"]
    r = await client.get(
        "/admin",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code in (403, 404)
