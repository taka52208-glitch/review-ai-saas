"""Auto-reply service for automated response generation and posting."""

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.models.connected_account import ConnectedAccount
from app.models.reply import Reply, ReplyStatus
from app.models.review import Review, ReviewStatus
from app.models.ai_generation_log import AIGenerationLog
from app.services.ai_service import generate_replies
from app.services.google_api import GoogleBusinessAPIClient
from app.services.meta_api import MetaAPIClient

logger = get_logger(__name__)


def should_auto_reply(account: ConnectedAccount, review: Review) -> bool:
    """Check if auto-reply should be triggered for this review.

    Args:
        account: The connected account
        review: The review to check

    Returns:
        True if auto-reply should be triggered
    """
    # Auto-reply must be enabled
    if not account.auto_reply_enabled:
        return False

    # Skip if already replied
    if review.status == ReviewStatus.REPLIED.value:
        return False

    # Skip if risk flag is set (potential controversy)
    if review.risk_flag:
        logger.debug(f"Skipping auto-reply for review {review.id}: risk_flag is True")
        return False

    # For Google: check star rating
    if review.platform == "google":
        star_rating = review.star_rating or 0
        if star_rating < account.auto_reply_min_star:
            logger.debug(
                f"Skipping auto-reply for review {review.id}: "
                f"star_rating {star_rating} < min {account.auto_reply_min_star}"
            )
            return False

    # For Instagram/Facebook: only risk_flag check (already done above)
    return True


async def execute_auto_reply(
    account: ConnectedAccount,
    review: Review,
    db: AsyncSession,
) -> Reply | None:
    """Execute auto-reply for a review.

    Args:
        account: The connected account
        review: The review to reply to
        db: Database session

    Returns:
        The created Reply object, or None if failed
    """
    try:
        logger.info(f"Executing auto-reply for review {review.id}")

        # Generate reply using AI
        from app.schemas.reply import ReplyTone
        tone = ReplyTone(account.auto_reply_tone)

        result = await generate_replies(
            review=review,
            tone=tone,
            emoji_enabled=False,
        )

        if not result.replies:
            logger.error(f"No replies generated for review {review.id}")
            return None

        # Select first reply
        reply_content = result.replies[0]

        # Post to platform
        post_success = await _post_to_platform(account, review, reply_content)

        if not post_success:
            logger.warning(f"Failed to post auto-reply to platform for review {review.id}")
            # Still save as draft for manual follow-up
            reply = Reply(
                review_id=review.id,
                content=reply_content,
                tone=account.auto_reply_tone,
                emoji_enabled=False,
                status=ReplyStatus.DRAFT.value,
                is_auto_generated=True,
            )
        else:
            # Successfully posted
            reply = Reply(
                review_id=review.id,
                content=reply_content,
                tone=account.auto_reply_tone,
                emoji_enabled=False,
                status=ReplyStatus.POSTED.value,
                posted_at=datetime.now(timezone.utc),
                is_auto_generated=True,
            )
            # Update review status
            review.status = ReviewStatus.REPLIED.value

        db.add(reply)

        # Log the generation
        log = AIGenerationLog(
            review_id=review.id,
            prompt=result.prompt,
            generated_replies={"replies": result.replies, "auto_reply": True},
            selected_index=0,
            model=result.model,
            tokens_used=result.tokens_used,
        )
        db.add(log)

        await db.commit()
        await db.refresh(reply)

        logger.info(
            f"Auto-reply {'posted' if post_success else 'drafted'} for review {review.id}"
        )
        return reply

    except Exception as e:
        logger.error(f"Error executing auto-reply for review {review.id}: {e}")
        return None


async def _post_to_platform(
    account: ConnectedAccount,
    review: Review,
    content: str,
) -> bool:
    """Post reply to the platform.

    Args:
        account: The connected account
        review: The review to reply to
        content: The reply content

    Returns:
        True if posted successfully
    """
    try:
        if review.platform == "google":
            async with GoogleBusinessAPIClient(account.access_token) as client:
                await client.reply_to_review(review.external_id, content)
            return True

        elif review.platform == "instagram":
            async with MetaAPIClient(account.access_token) as client:
                await client.reply_to_instagram_comment(review.external_id, content)
            return True

        elif review.platform == "facebook":
            async with MetaAPIClient(account.access_token) as client:
                await client.reply_to_facebook_comment(review.external_id, content)
            return True

        else:
            logger.warning(f"Unknown platform: {review.platform}")
            return False

    except Exception as e:
        logger.error(f"Error posting to {review.platform}: {e}")
        return False
