"""AI service for generating reply suggestions.

This module provides a unified interface for AI-powered reply generation,
delegating to claude_service for the actual implementation.
"""

from dataclasses import dataclass

from app.models.review import Review
from app.schemas.reply import ReplyTone
from app.services import claude_service


@dataclass
class GeneratedReplies:
    """Generated replies result."""

    replies: list[str]
    tokens_used: int
    model: str
    prompt: str


async def generate_replies(
    review: Review,
    tone: ReplyTone,
    emoji_enabled: bool,
) -> GeneratedReplies:
    """Generate AI reply suggestions for a review.

    Uses Claude API when configured, falls back to mock responses otherwise.
    """
    result = await claude_service.generate_replies(
        content=review.content,
        platform=review.platform,
        author_name=review.author_name,
        sentiment=review.sentiment or "normal",
        urgency=review.urgency or "low",
        risk_flag=review.risk_flag,
        tone=tone.value,
        emoji_enabled=emoji_enabled,
    )

    return GeneratedReplies(
        replies=result.replies,
        tokens_used=result.tokens_used,
        model=result.model,
        prompt=result.prompt,
    )
