"""Tests for replies API endpoints."""

import uuid

import pytest
from httpx import AsyncClient

from app.models.reply import Reply
from app.models.review import Review


class TestGenerateReplies:
    """Tests for AI reply generation."""

    async def test_generate_replies_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test generating replies successfully."""
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies/generate",
            headers=auth_headers,
            json={
                "tone": "polite",
                "emoji_enabled": False,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "replies" in data
        assert len(data["replies"]) == 3
        assert "tokens_used" in data

    async def test_generate_replies_with_emoji(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test generating replies with emoji enabled."""
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies/generate",
            headers=auth_headers,
            json={
                "tone": "casual",
                "emoji_enabled": True,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["replies"]) == 3

    async def test_generate_replies_different_tones(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test generating replies with different tones."""
        for tone in ["soft", "casual", "polite", "formal"]:
            response = await client.post(
                f"/api/reviews/{test_review.id}/replies/generate",
                headers=auth_headers,
                json={
                    "tone": tone,
                    "emoji_enabled": False,
                },
            )
            assert response.status_code == 200

    async def test_generate_replies_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Test generating replies for non-existent review."""
        fake_id = uuid.uuid4()
        response = await client.post(
            f"/api/reviews/{fake_id}/replies/generate",
            headers=auth_headers,
            json={
                "tone": "polite",
                "emoji_enabled": False,
            },
        )
        assert response.status_code == 404


class TestListReplies:
    """Tests for listing replies."""

    async def test_list_replies_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_reply: Reply,
    ):
        """Test listing replies successfully."""
        response = await client.get(
            f"/api/reviews/{test_reply.review_id}/replies",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    async def test_list_replies_empty(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test listing replies when none exist."""
        response = await client.get(
            f"/api/reviews/{test_review.id}/replies",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestCreateReply:
    """Tests for creating replies."""

    async def test_create_reply_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test creating a reply successfully."""
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies",
            headers=auth_headers,
            json={
                "content": "Thank you for your feedback!",
                "tone": "polite",
                "emoji_enabled": False,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["content"] == "Thank you for your feedback!"
        assert data["status"] == "draft"
        assert data["tone"] == "polite"

    async def test_create_reply_with_emoji(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test creating a reply with emoji enabled."""
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies",
            headers=auth_headers,
            json={
                "content": "Thanks! We appreciate it!",
                "tone": "casual",
                "emoji_enabled": True,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["emoji_enabled"] is True

    async def test_create_reply_empty_content(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test creating a reply with empty content."""
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies",
            headers=auth_headers,
            json={
                "content": "",
                "tone": "polite",
                "emoji_enabled": False,
            },
        )
        assert response.status_code == 422


class TestPostReply:
    """Tests for posting replies."""

    async def test_post_reply_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_reply: Reply,
    ):
        """Test posting a reply successfully."""
        response = await client.post(
            f"/api/reviews/{test_reply.review_id}/replies/{test_reply.id}/post",
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "posted"
        assert data["posted_at"] is not None

    async def test_post_reply_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test posting a non-existent reply."""
        fake_id = uuid.uuid4()
        response = await client.post(
            f"/api/reviews/{test_review.id}/replies/{fake_id}/post",
            headers=auth_headers,
        )
        assert response.status_code == 404


class TestDeleteReply:
    """Tests for deleting replies."""

    async def test_delete_reply_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_reply: Reply,
    ):
        """Test deleting a draft reply successfully."""
        response = await client.delete(
            f"/api/reviews/{test_reply.review_id}/replies/{test_reply.id}",
            headers=auth_headers,
        )
        assert response.status_code == 204

    async def test_delete_reply_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_review: Review,
    ):
        """Test deleting a non-existent reply."""
        fake_id = uuid.uuid4()
        response = await client.delete(
            f"/api/reviews/{test_review.id}/replies/{fake_id}",
            headers=auth_headers,
        )
        assert response.status_code == 404
