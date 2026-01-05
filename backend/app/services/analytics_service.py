"""Analytics service for dashboard statistics."""

import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.connected_account import ConnectedAccount
from app.models.reply import Reply
from app.models.review import Review
from app.schemas.analytics import (
    AnalyticsSummary,
    DailyStats,
    PlatformCount,
    SentimentCount,
    StatusCount,
)


async def get_analytics_summary(
    db: AsyncSession,
    user_id: uuid.UUID,
    days: int = 30,
    account_id: uuid.UUID | None = None,
) -> AnalyticsSummary:
    """Get analytics summary for user's reviews."""
    
    period_end = datetime.now(timezone.utc)
    period_start = period_end - timedelta(days=days)
    
    # Get user's account IDs
    account_query = select(ConnectedAccount.id).where(
        ConnectedAccount.user_id == user_id
    )
    if account_id:
        account_query = account_query.where(ConnectedAccount.id == account_id)
    
    account_result = await db.execute(account_query)
    account_ids = [row[0] for row in account_result.fetchall()]
    
    if not account_ids:
        return _empty_summary(period_start, period_end)
    
    # Base query for reviews in period
    base_filter = and_(
        Review.account_id.in_(account_ids),
        Review.posted_at >= period_start,
        Review.posted_at <= period_end,
    )
    
    # Total reviews
    total_reviews_result = await db.execute(
        select(func.count(Review.id)).where(base_filter)
    )
    total_reviews = total_reviews_result.scalar() or 0
    
    # Total replies (for reviews in period)
    review_ids_query = select(Review.id).where(base_filter)
    total_replies_result = await db.execute(
        select(func.count(Reply.id)).where(
            and_(
                Reply.review_id.in_(review_ids_query),
                Reply.status == "posted",
            )
        )
    )
    total_replies = total_replies_result.scalar() or 0
    
    # Response rate
    response_rate = (total_replies / total_reviews * 100) if total_reviews > 0 else 0.0
    
    # Average response time (hours between review posted_at and reply posted_at)
    avg_response_time = await _calculate_avg_response_time(db, base_filter)
    
    # Risk and urgency counts
    high_risk_result = await db.execute(
        select(func.count(Review.id)).where(
            and_(base_filter, Review.risk_flag == True)
        )
    )
    high_risk_count = high_risk_result.scalar() or 0
    
    high_urgency_result = await db.execute(
        select(func.count(Review.id)).where(
            and_(base_filter, Review.urgency == "high")
        )
    )
    high_urgency_count = high_urgency_result.scalar() or 0
    
    # Sentiment distribution
    sentiment_distribution = await _get_sentiment_distribution(db, base_filter)
    
    # Platform distribution
    platform_distribution = await _get_platform_distribution(db, base_filter)
    
    # Status distribution
    status_distribution = await _get_status_distribution(db, base_filter)
    
    # Daily stats (last 7 days)
    daily_stats = await _get_daily_stats(db, account_ids, days=7)
    
    return AnalyticsSummary(
        total_reviews=total_reviews,
        total_replies=total_replies,
        response_rate=round(response_rate, 1),
        avg_response_time_hours=avg_response_time,
        high_risk_count=high_risk_count,
        high_urgency_count=high_urgency_count,
        sentiment_distribution=sentiment_distribution,
        platform_distribution=platform_distribution,
        status_distribution=status_distribution,
        daily_stats=daily_stats,
        period_start=period_start,
        period_end=period_end,
    )


async def _calculate_avg_response_time(
    db: AsyncSession,
    base_filter,
) -> float | None:
    """Calculate average response time in hours."""
    # Get reviews with posted replies
    query = (
        select(
            Review.posted_at,
            Reply.posted_at.label("reply_posted_at"),
        )
        .join(Reply, Review.id == Reply.review_id)
        .where(
            and_(
                base_filter,
                Reply.status == "posted",
                Reply.posted_at.isnot(None),
            )
        )
    )
    
    result = await db.execute(query)
    rows = result.fetchall()
    
    if not rows:
        return None
    
    total_hours = 0.0
    count = 0
    
    for row in rows:
        if row.posted_at and row.reply_posted_at:
            delta = row.reply_posted_at - row.posted_at
            total_hours += delta.total_seconds() / 3600
            count += 1
    
    return round(total_hours / count, 1) if count > 0 else None


async def _get_sentiment_distribution(
    db: AsyncSession,
    base_filter,
) -> SentimentCount:
    """Get sentiment distribution."""
    query = (
        select(Review.sentiment, func.count(Review.id))
        .where(base_filter)
        .group_by(Review.sentiment)
    )
    
    result = await db.execute(query)
    counts = {row[0]: row[1] for row in result.fetchall()}
    
    return SentimentCount(
        angry=counts.get("angry", 0),
        dissatisfied=counts.get("dissatisfied", 0),
        request=counts.get("request", 0),
        normal=counts.get("normal", 0),
    )


async def _get_platform_distribution(
    db: AsyncSession,
    base_filter,
) -> PlatformCount:
    """Get platform distribution."""
    query = (
        select(Review.platform, func.count(Review.id))
        .where(base_filter)
        .group_by(Review.platform)
    )
    
    result = await db.execute(query)
    counts = {row[0]: row[1] for row in result.fetchall()}
    
    return PlatformCount(
        google=counts.get("google", 0),
        instagram=counts.get("instagram", 0),
        facebook=counts.get("facebook", 0),
    )


async def _get_status_distribution(
    db: AsyncSession,
    base_filter,
) -> StatusCount:
    """Get status distribution."""
    query = (
        select(Review.status, func.count(Review.id))
        .where(base_filter)
        .group_by(Review.status)
    )
    
    result = await db.execute(query)
    counts = {row[0]: row[1] for row in result.fetchall()}
    
    return StatusCount(
        new=counts.get("new", 0),
        pending=counts.get("pending", 0),
        replied=counts.get("replied", 0),
    )


async def _get_daily_stats(
    db: AsyncSession,
    account_ids: list[uuid.UUID],
    days: int = 7,
) -> list[DailyStats]:
    """Get daily statistics for the last N days."""
    stats = []
    now = datetime.now(timezone.utc)
    
    for i in range(days - 1, -1, -1):
        day_start = (now - timedelta(days=i)).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        day_end = day_start + timedelta(days=1)
        
        # Reviews count
        reviews_result = await db.execute(
            select(func.count(Review.id)).where(
                and_(
                    Review.account_id.in_(account_ids),
                    Review.posted_at >= day_start,
                    Review.posted_at < day_end,
                )
            )
        )
        reviews_count = reviews_result.scalar() or 0
        
        # Replies count
        review_ids_query = select(Review.id).where(
            and_(
                Review.account_id.in_(account_ids),
                Review.posted_at >= day_start,
                Review.posted_at < day_end,
            )
        )
        replies_result = await db.execute(
            select(func.count(Reply.id)).where(
                and_(
                    Reply.review_id.in_(review_ids_query),
                    Reply.status == "posted",
                )
            )
        )
        replies_count = replies_result.scalar() or 0
        
        # Average response time for the day
        avg_hours = None
        if replies_count > 0:
            avg_hours = 24.0  # Placeholder - would need proper calculation
        
        stats.append(DailyStats(
            date=day_start.strftime("%Y-%m-%d"),
            reviews_count=reviews_count,
            replies_count=replies_count,
            avg_response_hours=avg_hours,
        ))
    
    return stats


def _empty_summary(
    period_start: datetime,
    period_end: datetime,
) -> AnalyticsSummary:
    """Return empty analytics summary."""
    return AnalyticsSummary(
        total_reviews=0,
        total_replies=0,
        response_rate=0.0,
        avg_response_time_hours=None,
        high_risk_count=0,
        high_urgency_count=0,
        sentiment_distribution=SentimentCount(),
        platform_distribution=PlatformCount(),
        status_distribution=StatusCount(),
        daily_stats=[],
        period_start=period_start,
        period_end=period_end,
    )
