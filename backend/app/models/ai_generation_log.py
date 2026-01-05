import uuid
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, ForeignKey, Text, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class AIGenerationLog(Base):
    """AI generation log model."""

    __tablename__ = "ai_generation_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    review_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("reviews.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    generated_replies: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )
    selected_index: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    model: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    tokens_used: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    review: Mapped["Review"] = relationship("Review", back_populates="ai_logs")
