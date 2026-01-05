from datetime import datetime
from uuid import UUID
from enum import Enum

from pydantic import BaseModel


class Platform(str, Enum):
    """Supported platforms."""

    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    GOOGLE = "google"


class ReviewStatus(str, Enum):
    """Review status."""

    NEW = "new"
    PENDING = "pending"
    REPLIED = "replied"


class Sentiment(str, Enum):
    """Sentiment classification."""

    ANGRY = "angry"
    DISSATISFIED = "dissatisfied"
    REQUEST = "request"
    NORMAL = "normal"


class Urgency(str, Enum):
    """Urgency level."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Category(str, Enum):
    """Review category."""

    SERVICE = "service"
    PRODUCT = "product"
    DELIVERY = "delivery"
    PRICE = "price"
    OTHER = "other"


class ReviewAnalysis(BaseModel):
    """Review AI analysis result."""

    sentiment: Sentiment
    urgency: Urgency
    risk_flag: bool
    category: Category


class ReviewResponse(BaseModel):
    """Review response schema."""

    id: UUID
    account_id: UUID
    platform: Platform
    external_id: str
    author_name: str
    content: str
    star_rating: int | None = None
    status: ReviewStatus
    analysis: ReviewAnalysis | None = None
    posted_at: datetime
    fetched_at: datetime
    analyzed_at: datetime | None = None

    class Config:
        from_attributes = True


class ReviewListResponse(BaseModel):
    """Review list response schema."""

    reviews: list[ReviewResponse]
    total: int
    page: int
    per_page: int
