"""Google Business Profile API client."""

from dataclasses import dataclass
from datetime import datetime
from urllib.parse import urlencode

import httpx

from app.core.config import settings


@dataclass
class GoogleReview:
    """Review from Google Business Profile."""

    id: str
    author_name: str
    content: str
    star_rating: int
    posted_at: datetime
    reply_content: str | None = None


@dataclass
class OAuthTokens:
    """OAuth tokens from Google."""

    access_token: str
    refresh_token: str | None
    token_type: str
    expires_in: int | None = None


class GoogleBusinessAPIClient:
    """Client for Google Business Profile API."""

    BASE_URL = "https://mybusiness.googleapis.com/v4"
    ACCOUNT_MANAGEMENT_URL = "https://mybusinessaccountmanagement.googleapis.com/v1"

    def __init__(self, access_token: str):
        """Initialize client with access token."""
        self.access_token = access_token
        self._client = httpx.AsyncClient(
            timeout=30.0,
            headers={"Authorization": f"Bearer {access_token}"},
        )

    async def close(self):
        """Close HTTP client."""
        await self._client.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()

    async def list_accounts(self) -> list[dict]:
        """List all accessible accounts."""
        url = f"{self.ACCOUNT_MANAGEMENT_URL}/accounts"
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get("accounts", [])

    async def list_locations(self, account_id: str) -> list[dict]:
        """List all locations for an account."""
        url = f"{self.BASE_URL}/{account_id}/locations"
        response = await self._client.get(url)

        if response.status_code != 200:
            return []

        data = response.json()
        return data.get("locations", [])

    async def get_reviews(self, location_name: str, page_size: int = 50) -> list[GoogleReview]:
        """Get reviews for a location.

        Args:
            location_name: Full resource name (e.g., "accounts/123/locations/456")
            page_size: Number of reviews to fetch
        """
        url = f"{self.BASE_URL}/{location_name}/reviews"
        params = {"pageSize": str(page_size)}
        response = await self._client.get(url, params=params)

        if response.status_code != 200:
            return []

        data = response.json()
        reviews = []

        for item in data.get("reviews", []):
            # Parse timestamp
            try:
                create_time = item.get("createTime", "")
                posted_at = datetime.fromisoformat(create_time.replace("Z", "+00:00"))
            except (ValueError, KeyError):
                posted_at = datetime.now()

            # Get star rating from enum
            star_rating_map = {
                "ONE": 1,
                "TWO": 2,
                "THREE": 3,
                "FOUR": 4,
                "FIVE": 5,
            }
            star_rating = star_rating_map.get(item.get("starRating", ""), 0)

            # Get reply if exists
            reply_content = None
            if "reviewReply" in item:
                reply_content = item["reviewReply"].get("comment", "")

            reviews.append(
                GoogleReview(
                    id=item.get("reviewId", item.get("name", "")),
                    author_name=item.get("reviewer", {}).get("displayName", "Google User"),
                    content=item.get("comment", ""),
                    star_rating=star_rating,
                    posted_at=posted_at,
                    reply_content=reply_content,
                )
            )

        return reviews

    async def reply_to_review(self, review_name: str, message: str) -> bool:
        """Reply to a Google review.

        Args:
            review_name: Full resource name of the review
            message: Reply message
        """
        url = f"{self.BASE_URL}/{review_name}/reply"
        response = await self._client.put(url, json={"comment": message})

        return response.status_code == 200

    async def delete_review_reply(self, review_name: str) -> bool:
        """Delete a reply to a Google review."""
        url = f"{self.BASE_URL}/{review_name}/reply"
        response = await self._client.delete(url)

        return response.status_code == 200


def get_google_oauth_url(state: str, redirect_uri: str) -> str:
    """Generate Google OAuth authorization URL."""
    params = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": redirect_uri,
        "scope": "https://www.googleapis.com/auth/business.manage",
        "response_type": "code",
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"


async def exchange_code_for_token(code: str, redirect_uri: str) -> OAuthTokens | None:
    """Exchange authorization code for access token."""
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": redirect_uri,
        "code": code,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, data=data)

        if response.status_code != 200:
            return None

        result = response.json()
        return OAuthTokens(
            access_token=result["access_token"],
            refresh_token=result.get("refresh_token"),
            token_type=result.get("token_type", "Bearer"),
            expires_in=result.get("expires_in"),
        )


async def refresh_access_token(refresh_token: str) -> OAuthTokens | None:
    """Refresh access token using refresh token."""
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }

    async with httpx.AsyncClient() as client:
        response = await client.post(url, data=data)

        if response.status_code != 200:
            return None

        result = response.json()
        return OAuthTokens(
            access_token=result["access_token"],
            refresh_token=refresh_token,  # Keep the original refresh token
            token_type=result.get("token_type", "Bearer"),
            expires_in=result.get("expires_in"),
        )
