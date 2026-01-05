"""Tests for health check endpoint."""

import pytest
from httpx import AsyncClient


class TestHealthCheck:
    """Tests for health check endpoint."""

    async def test_health_check_success(self, client: AsyncClient):
        """Test health check returns healthy status."""
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert data["database"] == "connected"

    async def test_health_check_includes_version(self, client: AsyncClient):
        """Test health check includes version info."""
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["version"] == "0.1.0"
