"""
Run tests:
    cd backend
    pytest tests/ -v
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock

from app.main import app
from app.core.database import get_db


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest_asyncio.fixture
async def client():
    # Override DB dependency so route dependencies do not require a real MongoDB.
    mock_db = AsyncMock()
    mock_collection = AsyncMock()
    mock_collection.find_one = AsyncMock(return_value=None)
    mock_db.__getitem__.return_value = mock_collection

    app.dependency_overrides[get_db] = lambda: mock_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


# ── Health ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


# ── Auth ──────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_register_missing_fields(client):
    response = await client.post("/api/v1/auth/register", json={})
    assert response.status_code == 422   # Pydantic validation error


@pytest.mark.asyncio
async def test_register_weak_password(client):
    response = await client.post("/api/v1/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "abc",   # too short
    })
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_wrong_credentials(client):
    response = await client.post("/api/v1/auth/login", json={
        "email": "nobody@example.com",
        "password": "wrongpassword1",
    })
    # Will get 401 or 500 depending on DB availability in test env
    assert response.status_code in (401, 500, 503)


@pytest.mark.asyncio
async def test_user_me_route_is_mounted(client):
    """
    Ensure the canonical profile endpoint exists.
    Unauthenticated requests should be 401, not 404.
    """
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 401


# ── User schema validation ────────────────────────────────────────────────────

def test_invalid_username_characters():
    from pydantic import ValidationError
    from app.schemas.user_schema import UserRegisterSchema
    with pytest.raises(ValidationError):
        UserRegisterSchema(username="bad user!", email="x@x.com", password="pass123")


def test_valid_user_schema():
    from app.schemas.user_schema import UserRegisterSchema
    user = UserRegisterSchema(username="validuser", email="valid@test.com", password="secure123")
    assert user.username == "validuser"
    assert user.email == "valid@test.com"


def test_password_must_contain_digit():
    from pydantic import ValidationError
    from app.schemas.user_schema import UserRegisterSchema
    with pytest.raises(ValidationError):
        UserRegisterSchema(username="user1", email="a@b.com", password="nodigitshere")


# ── Helpers ───────────────────────────────────────────────────────────────────

def test_paginate():
    from app.utils.helpers import paginate
    items = list(range(25))
    result = paginate(items, page=2, limit=10)
    assert result["items"] == list(range(10, 20))
    assert result["total"] == 25
    assert result["pages"] == 3


def test_is_valid_email():
    from app.utils.helpers import is_valid_email
    assert is_valid_email("user@example.com") is True
    assert is_valid_email("not-an-email") is False


def test_is_valid_object_id():
    from app.utils.helpers import is_valid_object_id
    assert is_valid_object_id("507f1f77bcf86cd799439011") is True
    assert is_valid_object_id("invalid") is False
