from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.api.deps import CurrentUser, Database
from app.models.connected_account import ConnectedAccount
from app.models.review import Review, ReviewStatus
from app.schemas.review import (
    Category,
    Platform,
    ReviewAnalysis,
    ReviewListResponse,
    ReviewResponse,
    Sentiment,
    Urgency,
)

router = APIRouter(prefix="/reviews", tags=["reviews"])


def _to_review_response(review: Review) -> ReviewResponse:
    """Convert Review model to ReviewResponse schema."""
    analysis = None
    if review.sentiment and review.urgency and review.category:
        analysis = ReviewAnalysis(
            sentiment=Sentiment(review.sentiment),
            urgency=Urgency(review.urgency),
            risk_flag=review.risk_flag,
            category=Category(review.category),
        )

    return ReviewResponse(
        id=review.id,
        account_id=review.account_id,
        platform=Platform(review.platform),
        external_id=review.external_id,
        author_name=review.author_name,
        content=review.content,
        star_rating=review.star_rating,
        status=ReviewStatus(review.status),
        analysis=analysis,
        posted_at=review.posted_at,
        fetched_at=review.fetched_at,
        analyzed_at=review.analyzed_at,
    )


@router.get("", response_model=ReviewListResponse)
async def list_reviews(
    current_user: CurrentUser,
    db: Database,
    platform: Platform | None = None,
    status: ReviewStatus | None = None,
    risk_flag: bool | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
) -> ReviewListResponse:
    """List all reviews for the current user's connected accounts."""
    # Get user's connected account IDs
    account_query = select(ConnectedAccount.id).where(ConnectedAccount.user_id == current_user.id)
    account_result = await db.execute(account_query)
    account_ids = [row[0] for row in account_result.fetchall()]

    if not account_ids:
        return ReviewListResponse(reviews=[], total=0, page=page, per_page=per_page)

    # Build query
    query = select(Review).where(Review.account_id.in_(account_ids))

    # Apply filters
    if platform:
        query = query.where(Review.platform == platform.value)
    if status:
        query = query.where(Review.status == status.value)
    if risk_flag is not None:
        query = query.where(Review.risk_flag == risk_flag)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    # Apply pagination and ordering
    query = query.order_by(Review.posted_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    # Execute query
    result = await db.execute(query)
    reviews = result.scalars().all()

    return ReviewListResponse(
        reviews=[_to_review_response(r) for r in reviews],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(
    review_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> ReviewResponse:
    """Get a specific review by ID."""
    # Get user's connected account IDs
    account_query = select(ConnectedAccount.id).where(ConnectedAccount.user_id == current_user.id)
    account_result = await db.execute(account_query)
    account_ids = [row[0] for row in account_result.fetchall()]

    # Find review
    query = select(Review).where(Review.id == review_id, Review.account_id.in_(account_ids))
    result = await db.execute(query)
    review = result.scalar_one_or_none()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    return _to_review_response(review)


@router.patch("/{review_id}/status")
async def update_review_status(
    review_id: UUID,
    new_status: ReviewStatus,
    current_user: CurrentUser,
    db: Database,
) -> ReviewResponse:
    """Update review status."""
    # Get user's connected account IDs
    account_query = select(ConnectedAccount.id).where(ConnectedAccount.user_id == current_user.id)
    account_result = await db.execute(account_query)
    account_ids = [row[0] for row in account_result.fetchall()]

    # Find review
    query = select(Review).where(Review.id == review_id, Review.account_id.in_(account_ids))
    result = await db.execute(query)
    review = result.scalar_one_or_none()

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    # Update status
    review.status = new_status.value
    await db.commit()
    await db.refresh(review)

    return _to_review_response(review)
