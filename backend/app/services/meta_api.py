"""Meta Graph API client for Instagram and Facebook."""

from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlencode

import httpx

from app.core.config import settings


@dataclass
class MetaComment:
    """Comment from Meta platforms."""

    id: str
    author_name: str
    content: str
    posted_at: datetime
    platform: str  # "instagram" or "facebook"


@dataclass
class OAuthTokens:
    """OAuth tokens from Meta."""

    access_token: str
    token_type: str
    expires_in: int | None = None


class MetaAPIClient:
    """Client for Meta Graph API (Instagram/Facebook)."""

    BASE_URL = "https://graph.facebook.com/v18.0"

    def __init__(self, access_token: str):
        """Initialize client with access token."""
        self.access_token = access_token
        self._client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()

    def _build_url(self, endpoint: str, params: dict | None = None) -> str:
        """Build API URL with access token."""
        params = params or {}
        params["access_token"] = self.access_token
        return f"{self.BASE_URL}/{endpoint}?{urlencode(params)}"

    async def get_instagram_business_account(self, page_id: str) -> dict | None:
        """Get Instagram Business Account connected to a Facebook Page."""
        url = self._build_url(f"{page_id}", {"fields": "instagram_business_account"})
        response = await self._client.get(url)

        if response.status_code != 200:
            return None

        data = response.json()
        return data.get("instagram_business_account")

    async def get_instagram_media(self, ig_user_id: str, limit: int = 25) -> list[dict]:
        """Get recent media from Instagram account."""
        url = self._build_url(f"{ig_user_id}/media", {"fields": "id,caption,timestamp", "limit": str(limit)})
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get("data", [])

    async def get_instagram_comments(self, media_id: str) -> list[MetaComment]:
        """Get comments on an Instagram media."""
        url = self._build_url(f"{media_id}/comments", {"fields": "id,text,username,timestamp"})
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        comments = []

        for item in data.get("data", []):
            try:
                posted_at = datetime.fromisoformat(item["timestamp"].replace("Z", "+00:00"))
            except (ValueError, KeyError):
                posted_at = datetime.now()

            comments.append(
                MetaComment(
                    id=item["id"],
                    author_name=item.get("username", "Unknown"),
                    content=item.get("text", ""),
                    posted_at=posted_at,
                    platform="instagram",
                )
            )

        return comments

    async def reply_to_instagram_comment(self, comment_id: str, message: str) -> dict | None:
        """Reply to an Instagram comment."""
        url = self._build_url(f"{comment_id}/replies")
        response = await self._client.post(url, data={"message": message})

        if response.status_code != 200:
            return None

        return response.json()

    async def get_facebook_page_posts(self, page_id: str, limit: int = 25) -> list[dict]:
        """Get recent posts from a Facebook page."""
        url = self._build_url(f"{page_id}/posts", {"fields": "id,message,created_time", "limit": str(limit)})
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get("data", [])

    async def get_facebook_comments(self, post_id: str) -> list[MetaComment]:
        """Get comments on a Facebook post."""
        url = self._build_url(f"{post_id}/comments", {"fields": "id,message,from,created_time"})
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        comments = []

        for item in data.get("data", []):
            try:
                posted_at = datetime.fromisoformat(item["created_time"].replace("+0000", "+00:00"))
            except (ValueError, KeyError):
                posted_at = datetime.now()

            from_data = item.get("from", {})
            comments.append(
                MetaComment(
                    id=item["id"],
                    author_name=from_data.get("name", "Unknown"),
                    content=item.get("message", ""),
                    posted_at=posted_at,
                    platform="facebook",
                )
            )

        return comments

    async def reply_to_facebook_comment(self, comment_id: str, message: str) -> dict | None:
        """Reply to a Facebook comment."""
        url = self._build_url(f"{comment_id}/comments")
        response = await self._client.post(url, data={"message": message})

        if response.status_code != 200:
            return None

        return response.json()


def get_instagram_oauth_url(state: str, redirect_uri: str) -> str:
    """Generate Instagram OAuth authorization URL."""
    params = {
        "client_id": settings.META_APP_ID,
        "redirect_uri": redirect_uri,
        "scope": "instagram_basic,instagram_manage_comments,pages_show_list,pages_read_engagement",
        "response_type": "code",
        "state": state,
    }
    return f"https://api.instagram.com/oauth/authorize?{urlencode(params)}"


def get_facebook_oauth_url(state: str, redirect_uri: str) -> str:
    """Generate Facebook OAuth authorization URL."""
    params = {
        "client_id": settings.META_APP_ID,
        "redirect_uri": redirect_uri,
        "scope": "pages_show_list,pages_read_engagement,pages_manage_engagement",
        "response_type": "code",
        "state": state,
    }
    return f"https://www.facebook.com/v18.0/dialog/oauth?{urlencode(params)}"


async def exchange_code_for_token(code: str, redirect_uri: str) -> OAuthTokens | None:
    """Exchange authorization code for access token."""
    url = "https://graph.facebook.com/v18.0/oauth/access_token"
    params = {
        "client_id": settings.META_APP_ID,
        "client_secret": settings.META_APP_SECRET,
        "redirect_uri": redirect_uri,
        "code": code,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)

        if response.status_code != 200:
            return None

        data = response.json()
        return OAuthTokens(
            access_token=data["access_token"],
            token_type=data.get("token_type", "bearer"),
            expires_in=data.get("expires_in"),
        )


async def get_long_lived_token(short_lived_token: str) -> OAuthTokens | None:
    """Exchange short-lived token for long-lived token."""
    url = "https://graph.facebook.com/v18.0/oauth/access_token"
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": settings.META_APP_ID,
        "client_secret": settings.META_APP_SECRET,
        "fb_exchange_token": short_lived_token,
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)

        if response.status_code != 200:
            return None

        data = response.json()
        return OAuthTokens(
            access_token=data["access_token"],
            token_type=data.get("token_type", "bearer"),
            expires_in=data.get("expires_in"),
        )
