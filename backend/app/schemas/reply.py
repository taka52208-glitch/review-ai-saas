from datetime import datetime
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field


class ReplyTone(str, Enum):
    """Reply tone."""

    SOFT = "soft"
    CASUAL = "casual"
    POLITE = "polite"
    FORMAL = "formal"


class ReplyStatus(str, Enum):
    """Reply status."""

    DRAFT = "draft"
    POSTED = "posted"


class ReplyCreate(BaseModel):
    """Schema for creating a reply."""

    content: str = Field(..., min_length=1)
    tone: ReplyTone = ReplyTone.POLITE
    emoji_enabled: bool = False


class ReplyResponse(BaseModel):
    """Reply response schema."""

    id: UUID
    review_id: UUID
    content: str
    tone: ReplyTone
    emoji_enabled: bool
    status: ReplyStatus
    created_at: datetime
    posted_at: datetime | None = None

    class Config:
        from_attributes = True


class GenerateReplyRequest(BaseModel):
    """Schema for AI reply generation request."""

    tone: ReplyTone = ReplyTone.POLITE
    emoji_enabled: bool = False


class GeneratedRepliesResponse(BaseModel):
    """Schema for generated replies response."""

    replies: list[str]
    tokens_used: int
