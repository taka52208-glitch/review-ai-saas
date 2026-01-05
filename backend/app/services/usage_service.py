import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.usage_record import UsageRecord
from app.models.user import User
from app.schemas.billing import PLAN_CONFIG, SubscriptionPlan


class UsageService:
    """Service for tracking and managing usage."""

    @staticmethod
    def get_current_year_month() -> str:
        """Get current year-month string in YYYY-MM format."""
        return datetime.now(timezone.utc).strftime("%Y-%m")

    @staticmethod
    async def get_or_create_usage_record(
        user_id: uuid.UUID,
        db: AsyncSession,
    ) -> UsageRecord:
        """Get or create usage record for current month."""
        year_month = UsageService.get_current_year_month()

        result = await db.execute(
            select(UsageRecord).where(
                UsageRecord.user_id == user_id,
                UsageRecord.year_month == year_month,
            )
        )
        record = result.scalar_one_or_none()

        if not record:
            record = UsageRecord(
                user_id=user_id,
                year_month=year_month,
                ai_generation_count=0,
            )
            db.add(record)
            await db.commit()
            await db.refresh(record)

        return record

    @staticmethod
    def get_plan_limit(plan: str) -> int | None:
        """Get monthly limit for a plan."""
        try:
            plan_enum = SubscriptionPlan(plan)
            return PLAN_CONFIG[plan_enum]["monthly_limit"]
        except (ValueError, KeyError):
            return PLAN_CONFIG[SubscriptionPlan.FREE]["monthly_limit"]

    @staticmethod
    async def check_quota(
        user: User,
        db: AsyncSession,
    ) -> tuple[bool, int, int | None]:
        """Check if user has remaining quota.

        Returns:
            tuple: (has_quota, used_count, limit)
        """
        record = await UsageService.get_or_create_usage_record(user.id, db)
        limit = UsageService.get_plan_limit(user.subscription_plan)

        if limit is None:  # Unlimited
            return True, record.ai_generation_count, None

        has_quota = record.ai_generation_count < limit
        return has_quota, record.ai_generation_count, limit

    @staticmethod
    async def increment_usage(
        user_id: uuid.UUID,
        db: AsyncSession,
    ) -> UsageRecord:
        """Increment usage count."""
        record = await UsageService.get_or_create_usage_record(user_id, db)
        record.ai_generation_count += 1
        await db.commit()
        await db.refresh(record)
        return record

    @staticmethod
    async def get_usage_info(
        user: User,
        db: AsyncSession,
    ) -> dict:
        """Get usage information for display."""
        record = await UsageService.get_or_create_usage_record(user.id, db)
        limit = UsageService.get_plan_limit(user.subscription_plan)

        percentage = None
        if limit is not None and limit > 0:
            percentage = (record.ai_generation_count / limit) * 100

        return {
            "used": record.ai_generation_count,
            "limit": limit,
            "year_month": record.year_month,
            "percentage": percentage,
        }
