import uuid
from datetime import datetime, timezone
from typing import Any

import stripe
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.logging import get_logger
from app.models.billing_event import BillingEvent
from app.models.user import User
from app.schemas.billing import BillingPeriod, SubscriptionPlan

logger = get_logger(__name__)

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

# Stripe Price IDs (to be configured in environment or Stripe dashboard)
STRIPE_PRICES = {
    SubscriptionPlan.PRO: {
        BillingPeriod.MONTHLY: "price_pro_monthly",  # Replace with actual Stripe Price ID
        BillingPeriod.YEARLY: "price_pro_yearly",
    },
    SubscriptionPlan.ENTERPRISE: {
        BillingPeriod.MONTHLY: "price_enterprise_monthly",
        BillingPeriod.YEARLY: "price_enterprise_yearly",
    },
}


class BillingService:
    """Service for Stripe billing operations."""

    @staticmethod
    async def get_or_create_stripe_customer(
        user: User,
        db: AsyncSession,
    ) -> str:
        """Get existing or create new Stripe customer."""
        if user.stripe_customer_id:
            return user.stripe_customer_id

        customer = stripe.Customer.create(
            email=user.email,
            name=user.name,
            metadata={"user_id": str(user.id)},
        )

        user.stripe_customer_id = customer.id
        await db.commit()

        logger.info(f"Created Stripe customer {customer.id} for user {user.id}")
        return customer.id

    @staticmethod
    async def create_checkout_session(
        user: User,
        plan_id: str,
        billing_period: BillingPeriod,
        db: AsyncSession,
    ) -> tuple[str, str]:
        """Create Stripe Checkout Session."""
        customer_id = await BillingService.get_or_create_stripe_customer(user, db)

        plan = SubscriptionPlan(plan_id)
        price_id = STRIPE_PRICES[plan][billing_period]

        session = stripe.checkout.Session.create(
            customer=customer_id,
            mode="subscription",
            line_items=[{"price": price_id, "quantity": 1}],
            success_url=f"{settings.FRONTEND_URL}/billing/success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{settings.FRONTEND_URL}/pricing?canceled=true",
            subscription_data={
                "metadata": {"user_id": str(user.id)},
            },
            allow_promotion_codes=True,
        )

        logger.info(f"Created checkout session {session.id} for user {user.id}")
        return session.url, session.id

    @staticmethod
    async def create_customer_portal_session(
        user: User,
        db: AsyncSession,
    ) -> str:
        """Create Stripe Customer Portal session."""
        customer_id = await BillingService.get_or_create_stripe_customer(user, db)

        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=f"{settings.FRONTEND_URL}/pricing",
        )

        return session.url

    @staticmethod
    async def get_user_by_customer_id(
        customer_id: str,
        db: AsyncSession,
    ) -> User | None:
        """Get user by Stripe customer ID."""
        result = await db.execute(
            select(User).where(User.stripe_customer_id == customer_id)
        )
        return result.scalar_one_or_none()


class WebhookHandler:
    """Handler for Stripe webhook events."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def handle(self, event: Any) -> None:
        """Route event to appropriate handler."""
        handlers = {
            "checkout.session.completed": self._handle_checkout_completed,
            "customer.subscription.updated": self._handle_subscription_updated,
            "customer.subscription.deleted": self._handle_subscription_deleted,
            "invoice.paid": self._handle_invoice_paid,
            "invoice.payment_failed": self._handle_payment_failed,
        }

        handler = handlers.get(event.type)
        if handler:
            await handler(event.data.object)
            logger.info(f"Processed webhook event: {event.type}")
        else:
            logger.debug(f"Unhandled webhook event type: {event.type}")

        # Save event log for audit trail
        await self._save_event_log(event)

    async def _save_event_log(self, event: Any) -> None:
        """Save webhook event to database."""
        customer_id = None
        if hasattr(event.data.object, "customer"):
            customer_id = event.data.object.customer

        user = None
        if customer_id:
            user = await BillingService.get_user_by_customer_id(customer_id, self.db)

        billing_event = BillingEvent(
            stripe_event_id=event.id,
            event_type=event.type,
            user_id=user.id if user else None,
            stripe_customer_id=customer_id,
            payload=dict(event),
        )
        self.db.add(billing_event)
        await self.db.commit()

    def _get_plan_from_subscription(self, subscription: Any) -> str:
        """Extract plan ID from subscription."""
        # Get the first item's price ID and map to plan
        if subscription.get("items") and subscription["items"].get("data"):
            price_id = subscription["items"]["data"][0]["price"]["id"]
            for plan, periods in STRIPE_PRICES.items():
                if price_id in periods.values():
                    return plan.value
        return SubscriptionPlan.FREE.value

    async def _handle_checkout_completed(self, session: dict) -> None:
        """Handle successful checkout."""
        customer_id = session.get("customer")
        subscription_id = session.get("subscription")

        if not customer_id or not subscription_id:
            return

        user = await BillingService.get_user_by_customer_id(customer_id, self.db)
        if not user:
            logger.warning(f"No user found for customer {customer_id}")
            return

        # Get subscription details
        subscription = stripe.Subscription.retrieve(subscription_id)
        plan_id = self._get_plan_from_subscription(subscription)

        user.stripe_subscription_id = subscription_id
        user.subscription_plan = plan_id
        user.subscription_status = subscription.status
        user.subscription_current_period_end = datetime.fromtimestamp(
            subscription.current_period_end, tz=timezone.utc
        )
        await self.db.commit()

        logger.info(f"User {user.id} subscribed to {plan_id}")

    async def _handle_subscription_updated(self, subscription: dict) -> None:
        """Handle subscription updates (plan change, renewal)."""
        customer_id = subscription.get("customer")
        if not customer_id:
            return

        user = await BillingService.get_user_by_customer_id(customer_id, self.db)
        if not user:
            return

        plan_id = self._get_plan_from_subscription(subscription)
        user.subscription_plan = plan_id
        user.subscription_status = subscription.get("status", "active")
        user.subscription_current_period_end = datetime.fromtimestamp(
            subscription["current_period_end"], tz=timezone.utc
        )
        await self.db.commit()

        logger.info(f"User {user.id} subscription updated to {plan_id}")

    async def _handle_subscription_deleted(self, subscription: dict) -> None:
        """Handle subscription cancellation."""
        customer_id = subscription.get("customer")
        if not customer_id:
            return

        user = await BillingService.get_user_by_customer_id(customer_id, self.db)
        if not user:
            return

        user.subscription_plan = SubscriptionPlan.FREE.value
        user.subscription_status = "canceled"
        user.stripe_subscription_id = None
        user.subscription_current_period_end = None
        await self.db.commit()

        logger.info(f"User {user.id} subscription canceled")

    async def _handle_invoice_paid(self, invoice: dict) -> None:
        """Handle successful payment."""
        customer_id = invoice.get("customer")
        if not customer_id:
            return

        user = await BillingService.get_user_by_customer_id(customer_id, self.db)
        if not user:
            return

        # Update subscription status to active if it was past_due
        if user.subscription_status == "past_due":
            user.subscription_status = "active"
            await self.db.commit()
            logger.info(f"User {user.id} subscription reactivated after payment")

    async def _handle_payment_failed(self, invoice: dict) -> None:
        """Handle failed payment."""
        customer_id = invoice.get("customer")
        if not customer_id:
            return

        user = await BillingService.get_user_by_customer_id(customer_id, self.db)
        if not user:
            return

        user.subscription_status = "past_due"
        await self.db.commit()

        logger.warning(f"User {user.id} payment failed, marked as past_due")


async def is_event_processed(event_id: str, db: AsyncSession) -> bool:
    """Check if event has already been processed (idempotency)."""
    result = await db.execute(
        select(BillingEvent).where(BillingEvent.stripe_event_id == event_id)
    )
    return result.scalar_one_or_none() is not None
