"""Analytics schemas."""

from datetime import datetime
from pydantic import BaseModel


class SentimentCount(BaseModel):
    """Sentiment distribution count."""
    angry: int = 0
    dissatisfied: int = 0
    request: int = 0
    normal: int = 0


class PlatformCount(BaseModel):
    """Platform distribution count."""
    google: int = 0
    instagram: int = 0
    facebook: int = 0


class StatusCount(BaseModel):
    """Status distribution count."""
    new: int = 0
    pending: int = 0
    replied: int = 0


class DailyStats(BaseModel):
    """Daily statistics."""
    date: str
    reviews_count: int
    replies_count: int
    avg_response_hours: float | None


class AnalyticsSummary(BaseModel):
    """Analytics summary response."""
    # Overview
    total_reviews: int
    total_replies: int
    response_rate: float  # Percentage (0-100)
    avg_response_time_hours: float | None
    
    # Risk metrics
    high_risk_count: int
    high_urgency_count: int
    
    # Distributions
    sentiment_distribution: SentimentCount
    platform_distribution: PlatformCount
    status_distribution: StatusCount
    
    # Trends (last 7 days)
    daily_stats: list[DailyStats]
    
    # Period info
    period_start: datetime | None
    period_end: datetime | None


class AnalyticsQuery(BaseModel):
    """Query parameters for analytics."""
    days: int = 30  # Default to last 30 days
    account_id: str | None = None  # Filter by specific account
