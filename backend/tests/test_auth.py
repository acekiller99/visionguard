import pytest
from httpx import AsyncClient

from app.models.models import User


class TestLogin:
    async def test_login_success(self, client: AsyncClient, test_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    async def test_login_wrong_password(self, client: AsyncClient, test_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "wrongpassword1"},
        )
        assert resp.status_code == 401

    async def test_login_wrong_email(self, client: AsyncClient, test_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "wrong@example.com", "password": "testpassword123"},
        )
        assert resp.status_code == 401

    async def test_login_inactive_user(self, client: AsyncClient, inactive_user: User):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "inactive@example.com", "password": "inactivepass1"},
        )
        assert resp.status_code == 401

    async def test_login_validation_short_password(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "short"},
        )
        assert resp.status_code == 422

    async def test_login_validation_invalid_email(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "not-an-email", "password": "testpassword123"},
        )
        assert resp.status_code == 422


class TestRefreshToken:
    async def test_refresh_success(self, client: AsyncClient, test_user: User):
        login_resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"},
        )
        refresh_token = login_resp.json()["refresh_token"]

        resp = await client.post(
            "/api/v1/auth/refresh",
            params={"token": refresh_token},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_refresh_with_access_token_fails(self, client: AsyncClient, test_user: User):
        login_resp = await client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"},
        )
        access_token = login_resp.json()["access_token"]

        resp = await client.post(
            "/api/v1/auth/refresh",
            params={"token": access_token},
        )
        assert resp.status_code == 401

    async def test_refresh_with_invalid_token(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/auth/refresh",
            params={"token": "invalid-token"},
        )
        assert resp.status_code == 401


class TestGetMe:
    async def test_get_me_success(self, client: AsyncClient, auth_headers: dict, test_user: User):
        resp = await client.get("/api/v1/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == "test@example.com"
        assert data["full_name"] == "Test User"
        assert data["role"] == "admin"
        assert "id" in data
        assert "is_active" in data

    async def test_get_me_no_token(self, client: AsyncClient):
        resp = await client.get("/api/v1/auth/me")
        assert resp.status_code == 403

    async def test_get_me_invalid_token(self, client: AsyncClient):
        resp = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token"},
        )
        assert resp.status_code == 401
