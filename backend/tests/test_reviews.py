"""Tests for reviews API endpoints."""

import uuid

import pytest
from httpx import AsyncClient

from app.models.connected_account import ConnectedAccount
from app.models.review import Review
from app.models.user import User


class TestListReviews:
    """Tests for listing reviews."""

    async def test_list_reviews_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test listing reviews successfully."""
        response = await client.get("/api/reviews", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "reviews" in data
        assert "total" in data
        assert data["total"] >= 1
        assert len(data["reviews"]) >= 1

    async def test_list_reviews_filter_by_platform(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test filtering reviews by platform."""
        response = await client.get(
            "/api/reviews",
            headers=auth_headers,
            params={"platform": "google"},
        )
        assert response.status_code == 200
        data = response.json()
        for review in data["reviews"]:
            assert review["platform"] == "google"

    async def test_list_reviews_filter_by_status(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test filtering reviews by status."""
        response = await client.get(
            "/api/reviews",
            headers=auth_headers,
            params={"status": "new"},
        )
        assert response.status_code == 200
        data = response.json()
        for review in data["reviews"]:
            assert review["status"] == "new"

    async def test_list_reviews_filter_by_risk_flag(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test filtering reviews by risk flag."""
        response = await client.get(
            "/api/reviews",
            headers=auth_headers,
            params={"risk_flag": False},
        )
        assert response.status_code == 200
        data = response.json()
        for review in data["reviews"]:
            assert review["analysis"]["risk_flag"] is False

    async def test_list_reviews_pagination(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test pagination of reviews."""
        response = await client.get(
            "/api/reviews",
            headers=auth_headers,
            params={"page": 1, "per_page": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["per_page"] == 5
        assert len(data["reviews"]) <= 5

    async def test_list_reviews_no_auth(self, client: AsyncClient):
        """Test listing reviews without authentication."""
        response = await client.get("/api/reviews")
        assert response.status_code == 403

    async def test_list_reviews_empty(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test listing reviews when user has no connected accounts."""
        # This test uses auth_headers but the user has no reviews in this context
        # since test_review fixture is not used
        response = await client.get("/api/reviews", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["reviews"] == []


class TestGetReview:
    """Tests for getting a single review."""

    async def test_get_review_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test getting a review successfully."""
        response = await client.get(
            f"/api/reviews/{test_review.id}",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_review.id)
        assert data["content"] == test_review.content
        assert data["author_name"] == test_review.author_name

    async def test_get_review_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test getting a non-existent review."""
        fake_id = uuid.uuid4()
        response = await client.get(
            f"/api/reviews/{fake_id}",
            headers=auth_headers,
        )
        assert response.status_code == 404

    async def test_get_review_no_auth(
        self,
        client: AsyncClient,
        test_review: Review,
    ):
        """Test getting a review without authentication."""
        response = await client.get(f"/api/reviews/{test_review.id}")
        assert response.status_code == 403


class TestUpdateReviewStatus:
    """Tests for updating review status."""

    async def test_update_status_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test updating review status successfully."""
        response = await client.patch(
            f"/api/reviews/{test_review.id}/status",
            headers=auth_headers,
            params={"new_status": "pending"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "pending"

    async def test_update_status_to_replied(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test updating review status to replied."""
        response = await client.patch(
            f"/api/reviews/{test_review.id}/status",
            headers=auth_headers,
            params={"new_status": "replied"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "replied"

    async def test_update_status_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test updating status of non-existent review."""
        fake_id = uuid.uuid4()
        response = await client.patch(
            f"/api/reviews/{fake_id}/status",
            headers=auth_headers,
            params={"new_status": "pending"},
        )
        assert response.status_code == 404
