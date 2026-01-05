"""Analytics API endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.base import get_db
from app.models.user import User
from app.schemas.analytics import AnalyticsSummary
from app.services.analytics_service import get_analytics_summary

router = APIRouter()


@router.get("/summary", response_model=AnalyticsSummary)
async def get_summary(
    days: int = Query(default=30, ge=1, le=365, description="Period in days"),
    account_id: uuid.UUID | None = Query(default=None, description="Filter by account"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AnalyticsSummary:
    """Get analytics summary for the authenticated user.
    
    Returns:
        - Total reviews and replies
        - Response rate percentage
        - Average response time in hours
        - Risk and urgency counts
        - Sentiment, platform, and status distributions
        - Daily statistics for the last 7 days
    """
    return await get_analytics_summary(
        db=db,
        user_id=current_user.id,
        days=days,
        account_id=account_id,
    )
