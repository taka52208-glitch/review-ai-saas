from fastapi import APIRouter
from pydantic import BaseModel

from app.api.deps import CurrentUser, Database
from app.services.sync_service import sync_reviews

router = APIRouter(prefix="/reviews", tags=["sync"])


class SyncResponse(BaseModel):
    """Response for sync endpoint."""

    message: str
    total_fetched: int
    new_reviews: int
    updated_reviews: int
    analyzed_reviews: int


@router.post("/sync", response_model=SyncResponse)
async def sync_all_reviews(
    current_user: CurrentUser,
    db: Database,
) -> SyncResponse:
    """Sync reviews from all connected platforms.

    This endpoint fetches new reviews from all connected accounts,
    analyzes them with AI, and stores them in the database.
    """
    result = await sync_reviews(current_user.id, db)

    return SyncResponse(
        message=f"Synced {result.new_reviews} new reviews from {result.total_fetched} total",
        total_fetched=result.total_fetched,
        new_reviews=result.new_reviews,
        updated_reviews=result.updated_reviews,
        analyzed_reviews=result.analyzed_reviews,
    )
