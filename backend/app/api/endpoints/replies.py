from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, Database
from app.models.ai_generation_log import AIGenerationLog
from app.models.connected_account import ConnectedAccount
from app.models.reply import Reply, ReplyStatus
from app.models.review import Review
from app.models.review import ReviewStatus as ReviewStatusModel
from app.schemas.reply import (
    GenerateReplyRequest,
    GeneratedRepliesResponse,
    ReplyCreate,
    ReplyResponse,
    ReplyStatus as ReplyStatusSchema,
    ReplyTone,
)
from app.services.ai_service import generate_replies
from app.services.usage_service import UsageService

router = APIRouter(prefix="/reviews/{review_id}/replies", tags=["replies"])


async def _get_review_for_user(review_id: UUID, user_id: UUID, db) -> Review:
    """Get review and verify ownership."""
    # Get user's connected account IDs
    account_query = select(ConnectedAccount.id).where(ConnectedAccount.user_id == user_id)
    account_result = await db.execute(account_query)
    account_ids = [row[0] for row in account_result.fetchall()]

    if not account_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    # Find review
    query = select(Review).where(Review.id == review_id, Review.account_id.in_(account_ids))
    result = await db.execute(query)
    review = result.scalar_one_or_none()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    return review


@router.post("/generate", response_model=GeneratedRepliesResponse)
async def generate_reply_suggestions(
    review_id: UUID,
    request: GenerateReplyRequest,
    current_user: CurrentUser,
    db: Database,
) -> GeneratedRepliesResponse:
    """Generate AI reply suggestions for a review."""
    # Check usage quota
    has_quota, used, limit = await UsageService.check_quota(current_user, db)
    if not has_quota:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "QUOTA_EXCEEDED",
                "message": f"月間上限({limit}回)に達しました。プランをアップグレードしてください。",
                "used": used,
                "limit": limit,
            },
        )

    review = await _get_review_for_user(review_id, current_user.id, db)

    # Generate replies
    result = await generate_replies(
        review=review,
        tone=request.tone,
        emoji_enabled=request.emoji_enabled,
    )

    # Increment usage count
    await UsageService.increment_usage(current_user.id, db)

    # Log the generation
    log = AIGenerationLog(
        review_id=review_id,
        prompt=result.prompt,
        generated_replies={"replies": result.replies},
        model=result.model,
        tokens_used=result.tokens_used,
    )
    db.add(log)
    await db.commit()

    return GeneratedRepliesResponse(
        replies=result.replies,
        tokens_used=result.tokens_used,
    )


@router.get("", response_model=list[ReplyResponse])
async def list_replies(
    review_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> list[ReplyResponse]:
    """List all replies for a review."""
    await _get_review_for_user(review_id, current_user.id, db)

    query = select(Reply).where(Reply.review_id == review_id).order_by(Reply.created_at.desc())
    result = await db.execute(query)
    replies = result.scalars().all()

    return [
        ReplyResponse(
            id=r.id,
            review_id=r.review_id,
            content=r.content,
            tone=ReplyTone(r.tone),
            emoji_enabled=r.emoji_enabled,
            status=ReplyStatusSchema(r.status),
            created_at=r.created_at,
            posted_at=r.posted_at,
        )
        for r in replies
    ]


@router.post("", response_model=ReplyResponse, status_code=status.HTTP_201_CREATED)
async def create_reply(
    review_id: UUID,
    reply_data: ReplyCreate,
    current_user: CurrentUser,
    db: Database,
) -> ReplyResponse:
    """Create a new reply (draft)."""
    await _get_review_for_user(review_id, current_user.id, db)

    reply = Reply(
        review_id=review_id,
        content=reply_data.content,
        tone=reply_data.tone.value,
        emoji_enabled=reply_data.emoji_enabled,
        status=ReplyStatus.DRAFT.value,
    )
    db.add(reply)
    await db.commit()
    await db.refresh(reply)

    return ReplyResponse(
        id=reply.id,
        review_id=reply.review_id,
        content=reply.content,
        tone=ReplyTone(reply.tone),
        emoji_enabled=reply.emoji_enabled,
        status=ReplyStatusSchema(reply.status),
        created_at=reply.created_at,
        posted_at=reply.posted_at,
    )


@router.post("/{reply_id}/post", response_model=ReplyResponse)
async def post_reply(
    review_id: UUID,
    reply_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> ReplyResponse:
    """Post a reply to the platform.

    In production, this would call the platform API to post the reply.
    """
    review = await _get_review_for_user(review_id, current_user.id, db)

    # Find reply
    query = select(Reply).where(Reply.id == reply_id, Reply.review_id == review_id)
    result = await db.execute(query)
    reply = result.scalar_one_or_none()

    if not reply:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found",
        )

    if reply.status == ReplyStatus.POSTED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reply already posted",
        )

    # In production: Call platform API to post the reply
    # For now, just update the status

    # Update reply status
    reply.status = ReplyStatus.POSTED.value
    reply.posted_at = datetime.now(timezone.utc)

    # Update review status to replied
    review.status = ReviewStatusModel.REPLIED.value

    await db.commit()
    await db.refresh(reply)

    return ReplyResponse(
        id=reply.id,
        review_id=reply.review_id,
        content=reply.content,
        tone=ReplyTone(reply.tone),
        emoji_enabled=reply.emoji_enabled,
        status=ReplyStatusSchema(reply.status),
        created_at=reply.created_at,
        posted_at=reply.posted_at,
    )


@router.delete("/{reply_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reply(
    review_id: UUID,
    reply_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> None:
    """Delete a draft reply."""
    await _get_review_for_user(review_id, current_user.id, db)

    # Find reply
    query = select(Reply).where(Reply.id == reply_id, Reply.review_id == review_id)
    result = await db.execute(query)
    reply = result.scalar_one_or_none()

    if not reply:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reply not found",
        )

    if reply.status == ReplyStatus.POSTED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete posted reply",
        )

    await db.delete(reply)
    await db.commit()
