import uuid
from datetime import datetime, timezone
from enum import Enum

from sqlalchemy import String, DateTime, ForeignKey, Text, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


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


class Review(Base):
    """Review/comment model."""

    __tablename__ = "reviews"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("connected_accounts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    external_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )
    author_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    star_rating: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=ReviewStatus.NEW.value,
    )
    # AI Analysis
    sentiment: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    urgency: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    risk_flag: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )
    category: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
    )
    # Timestamps
    posted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    analyzed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    # Relationships
    account: Mapped["ConnectedAccount"] = relationship("ConnectedAccount", back_populates="reviews")
    replies: Mapped[list["Reply"]] = relationship(
        "Reply",
        back_populates="review",
        cascade="all, delete-orphan",
    )
    ai_logs: Mapped[list["AIGenerationLog"]] = relationship(
        "AIGenerationLog",
        back_populates="review",
        cascade="all, delete-orphan",
    )
