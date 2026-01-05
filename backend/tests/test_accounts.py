"""Tests for connected accounts API endpoints."""

import uuid

import pytest
from httpx import AsyncClient

from app.models.connected_account import ConnectedAccount
from app.models.user import User


class TestListAccounts:
    """Tests for listing connected accounts."""

    async def test_list_accounts_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_account: ConnectedAccount,
    ):
        """Test listing connected accounts successfully."""
        response = await client.get("/api/accounts", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["platform"] == "google"

    async def test_list_accounts_empty(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test listing accounts when none exist."""
        response = await client.get("/api/accounts", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    async def test_list_accounts_no_auth(self, client: AsyncClient):
        """Test listing accounts without authentication."""
        response = await client.get("/api/accounts")
        assert response.status_code == 403


class TestOAuthStart:
    """Tests for OAuth flow start."""

    async def test_oauth_start_instagram(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test starting Instagram OAuth flow."""
        response = await client.get(
            "/api/accounts/oauth/instagram/start",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "auth_url" in data
        assert "state" in data
        assert "instagram" in data["auth_url"]

    async def test_oauth_start_facebook(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test starting Facebook OAuth flow."""
        response = await client.get(
            "/api/accounts/oauth/facebook/start",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "auth_url" in data
        assert "facebook" in data["auth_url"]

    async def test_oauth_start_google(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test starting Google OAuth flow."""
        response = await client.get(
            "/api/accounts/oauth/google/start",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert "auth_url" in data
        assert "google" in data["auth_url"]


class TestCreateAccount:
    """Tests for creating connected accounts."""

    async def test_create_account_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test creating a connected account successfully."""
        response = await client.post(
            "/api/accounts",
            headers=auth_headers,
            json={
                "platform": "instagram",
                "account_name": "Test Instagram",
                "external_account_id": "ig-123456",
                "access_token": "test_access_token",
                "refresh_token": "test_refresh_token",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["platform"] == "instagram"
        assert data["account_name"] == "Test Instagram"

    async def test_create_account_update_existing(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_account: ConnectedAccount,
    ):
        """Test updating an existing connected account."""
        response = await client.post(
            "/api/accounts",
            headers=auth_headers,
            json={
                "platform": test_account.platform,
                "account_name": "Updated Name",
                "external_account_id": test_account.external_account_id,
                "access_token": "new_access_token",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["account_name"] == "Updated Name"


class TestDeleteAccount:
    """Tests for deleting connected accounts."""

    async def test_delete_account_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_account: ConnectedAccount,
    ):
        """Test deleting a connected account successfully."""
        response = await client.delete(
            f"/api/accounts/{test_account.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204

    async def test_delete_account_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test deleting a non-existent account."""
        fake_id = uuid.uuid4()
        response = await client.delete(
            f"/api/accounts/{fake_id}",
            headers=auth_headers,
        )
        assert response.status_code == 404

    async def test_delete_account_no_auth(
        self,
        client: AsyncClient,
        test_account: ConnectedAccount,
    ):
        """Test deleting an account without authentication."""
        response = await client.delete(f"/api/accounts/{test_account.id}")
        assert response.status_code == 403
