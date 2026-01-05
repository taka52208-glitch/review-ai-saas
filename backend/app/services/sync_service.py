"""Service for syncing reviews from external platforms."""

import asyncio
import random
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.models.connected_account import ConnectedAccount
from app.models.review import Review, ReviewStatus
from app.services import claude_service
from app.services.meta_api import MetaAPIClient
from app.services.google_api import GoogleBusinessAPIClient
from app.services.auto_reply_service import should_auto_reply, execute_auto_reply

logger = get_logger(__name__)


@dataclass
class SyncResult:
    """Result of a sync operation."""

    total_fetched: int
    new_reviews: int
    updated_reviews: int
    analyzed_reviews: int


# Mock review data for development (when API keys not configured)
MOCK_REVIEWS = [
    {
        "author_name": "田中太郎",
        "content": "対応が遅くて困りました。もう少し迅速に対応していただきたいです。",
        "star_rating": 2,
    },
    {
        "author_name": "佐藤花子",
        "content": "素晴らしいサービスでした！スタッフの方も親切で、また利用したいと思います。",
        "star_rating": 5,
    },
    {
        "author_name": "鈴木一郎",
        "content": "商品の品質に問題がありました。返品対応をお願いしたいです。",
        "star_rating": 1,
    },
    {
        "author_name": "山田美咲",
        "content": "配送が予定より遅れましたが、商品自体は良かったです。",
        "star_rating": 3,
    },
    {
        "author_name": "高橋健太",
        "content": "価格がもう少し安いと嬉しいです。品質は良いのですが...",
        "star_rating": 3,
    },
    {
        "author_name": "渡辺あかり",
        "content": "いつも利用しています。安定したサービスで助かっています。",
        "star_rating": 4,
    },
]


async def _fetch_instagram_comments(account: ConnectedAccount) -> list[dict]:
    """Fetch comments from Instagram."""
    if not settings.META_APP_ID:
        return _generate_mock_reviews(account, 1, 3)

    reviews = []
    async with MetaAPIClient(account.access_token) as client:
        # Get Instagram business account
        ig_account = await client.get_instagram_business_account(account.external_account_id)
        if not ig_account:
            return []

        ig_user_id = ig_account.get("id")
        if not ig_user_id:
            return []

        # Get recent media
        media_list = await client.get_instagram_media(ig_user_id, limit=10)

        # Get comments for each media
        for media in media_list:
            comments = await client.get_instagram_comments(media["id"])
            for comment in comments:
                reviews.append(
                    {
                        "external_id": comment.id,
                        "author_name": comment.author_name,
                        "content": comment.content,
                        "star_rating": None,
                        "posted_at": comment.posted_at,
                    }
                )

    return reviews


async def _fetch_facebook_comments(account: ConnectedAccount) -> list[dict]:
    """Fetch comments from Facebook."""
    if not settings.META_APP_ID:
        return _generate_mock_reviews(account, 1, 3)

    reviews = []
    async with MetaAPIClient(account.access_token) as client:
        # Get recent posts
        posts = await client.get_facebook_page_posts(account.external_account_id, limit=10)

        # Get comments for each post
        for post in posts:
            comments = await client.get_facebook_comments(post["id"])
            for comment in comments:
                reviews.append(
                    {
                        "external_id": comment.id,
                        "author_name": comment.author_name,
                        "content": comment.content,
                        "star_rating": None,
                        "posted_at": comment.posted_at,
                    }
                )

    return reviews


async def _fetch_google_reviews(account: ConnectedAccount) -> list[dict]:
    """Fetch reviews from Google Business Profile."""
    if not settings.GOOGLE_CLIENT_ID:
        return _generate_mock_reviews(account, 1, 3)

    reviews = []
    async with GoogleBusinessAPIClient(account.access_token) as client:
        # The external_account_id should be the location name
        google_reviews = await client.get_reviews(account.external_account_id)

        for review in google_reviews:
            # Skip if already replied
            if review.reply_content:
                continue

            reviews.append(
                {
                    "external_id": review.id,
                    "author_name": review.author_name,
                    "content": review.content,
                    "star_rating": review.star_rating,
                    "posted_at": review.posted_at,
                }
            )

    return reviews


def _generate_mock_reviews(account: ConnectedAccount, min_count: int, max_count: int) -> list[dict]:
    """Generate mock reviews for development."""
    num_reviews = random.randint(min_count, max_count)
    reviews = []

    for _ in range(num_reviews):
        mock = random.choice(MOCK_REVIEWS)
        reviews.append(
            {
                "external_id": f"{account.platform}-{uuid.uuid4().hex[:8]}",
                "author_name": mock["author_name"],
                "content": mock["content"],
                "star_rating": mock["star_rating"] if account.platform == "google" else None,
                "posted_at": datetime.now(timezone.utc),
            }
        )

    return reviews


async def _fetch_reviews_from_platform(account: ConnectedAccount) -> list[dict]:
    """Fetch reviews from a specific platform."""
    platform_handlers = {
        "instagram": _fetch_instagram_comments,
        "facebook": _fetch_facebook_comments,
        "google": _fetch_google_reviews,
    }

    handler = platform_handlers.get(account.platform)
    if not handler:
        return []

    return await handler(account)


async def _analyze_review(review_data: dict, platform: str) -> dict:
    """Analyze a review using Claude API."""
    result = await claude_service.analyze_review(
        content=review_data["content"],
        platform=platform,
        author_name=review_data["author_name"],
        star_rating=review_data.get("star_rating"),
    )

    return {
        "sentiment": result.sentiment.value,
        "urgency": result.urgency.value,
        "risk_flag": result.risk_flag,
        "category": result.category.value,
    }


async def sync_reviews(user_id: uuid.UUID, db: AsyncSession) -> SyncResult:
    """Sync reviews from all connected accounts for a user."""
    # Get all connected accounts
    query = select(ConnectedAccount).where(ConnectedAccount.user_id == user_id)
    result = await db.execute(query)
    accounts = result.scalars().all()

    total_fetched = 0
    new_reviews = 0
    updated_reviews = 0
    analyzed_reviews = 0

    for account in accounts:
        # Fetch reviews from platform
        platform_reviews = await _fetch_reviews_from_platform(account)
        total_fetched += len(platform_reviews)

        for review_data in platform_reviews:
            # Check if review already exists
            existing_query = select(Review).where(Review.external_id == review_data["external_id"])
            existing_result = await db.execute(existing_query)
            existing = existing_result.scalar_one_or_none()

            if existing:
                # Update existing review if content changed
                if existing.content != review_data["content"]:
                    existing.content = review_data["content"]
                    # Re-analyze if content changed
                    analysis = await _analyze_review(review_data, account.platform)
                    existing.sentiment = analysis["sentiment"]
                    existing.urgency = analysis["urgency"]
                    existing.risk_flag = analysis["risk_flag"]
                    existing.category = analysis["category"]
                    existing.analyzed_at = datetime.now(timezone.utc)
                    updated_reviews += 1
                    analyzed_reviews += 1
            else:
                # Analyze new review
                analysis = await _analyze_review(review_data, account.platform)

                # Create new review
                review = Review(
                    account_id=account.id,
                    platform=account.platform,
                    external_id=review_data["external_id"],
                    author_name=review_data["author_name"],
                    content=review_data["content"],
                    star_rating=review_data.get("star_rating"),
                    status=ReviewStatus.NEW.value,
                    sentiment=analysis["sentiment"],
                    urgency=analysis["urgency"],
                    risk_flag=analysis["risk_flag"],
                    category=analysis["category"],
                    posted_at=review_data["posted_at"],
                    analyzed_at=datetime.now(timezone.utc),
                )
                db.add(review)
                await db.flush()  # Flush to get the review ID

                # Check and execute auto-reply if conditions are met
                if should_auto_reply(account, review):
                    logger.info(
                        f"Auto-reply triggered for review {review.id} "
                        f"(platform={review.platform}, star={review.star_rating})"
                    )
                    auto_reply = await execute_auto_reply(account, review, db)
                    if auto_reply:
                        logger.info(f"Auto-reply created: {auto_reply.id}")

                new_reviews += 1
                analyzed_reviews += 1

    await db.commit()

    return SyncResult(
        total_fetched=total_fetched,
        new_reviews=new_reviews,
        updated_reviews=updated_reviews,
        analyzed_reviews=analyzed_reviews,
    )
