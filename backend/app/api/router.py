from fastapi import APIRouter

from app.api.endpoints import accounts, analytics, auth, billing, health, replies, reviews, sync, users

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(accounts.router)
api_router.include_router(reviews.router)
api_router.include_router(replies.router)
api_router.include_router(sync.router)
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(billing.router)
