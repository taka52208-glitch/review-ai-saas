from fastapi import APIRouter, HTTPException, Request, Header, status

import stripe

from app.api.deps import CurrentUser, Database
from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.billing import (
    BillingPeriod,
    CheckoutRequest,
    CheckoutResponse,
    PlansResponse,
    PlanInfo,
    PortalResponse,
    SubscriptionPlan,
    SubscriptionResponse,
    SubscriptionStatus,
    UsageResponse,
    PLAN_CONFIG,
)
from app.services.billing_service import (
    BillingService,
    WebhookHandler,
    is_event_processed,
)
from app.services.usage_service import UsageService

logger = get_logger(__name__)
router = APIRouter(prefix="/billing", tags=["billing"])


@router.get("/plans", response_model=PlansResponse)
async def get_plans() -> PlansResponse:
    """Get available subscription plans."""
    plans = [
        PlanInfo(
            id=plan.value,
            name=config["name"],
            monthly_limit=config["monthly_limit"],
            price_monthly=config["price_monthly"],
            price_yearly=config["price_yearly"],
            features=config["features"],
        )
        for plan, config in PLAN_CONFIG.items()
    ]
    return PlansResponse(plans=plans)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    request: CheckoutRequest,
    current_user: CurrentUser,
    db: Database,
) -> CheckoutResponse:
    """Create Stripe Checkout session for subscription."""
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment system not configured",
        )

    try:
        checkout_url, session_id = await BillingService.create_checkout_session(
            user=current_user,
            plan_id=request.plan_id,
            billing_period=request.billing_period,
            db=db,
        )
        return CheckoutResponse(checkout_url=checkout_url, session_id=session_id)
    except stripe.error.StripeError as e:
        logger.error(f"Stripe error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Payment system error",
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    current_user: CurrentUser,
) -> SubscriptionResponse:
    """Get current subscription information."""
    return SubscriptionResponse(
        plan=SubscriptionPlan(current_user.subscription_plan),
        status=SubscriptionStatus(current_user.subscription_status),
        current_period_end=current_user.subscription_current_period_end,
        stripe_subscription_id=current_user.stripe_subscription_id,
    )


@router.post("/portal", response_model=PortalResponse)
async def create_portal_session(
    current_user: CurrentUser,
    db: Database,
) -> PortalResponse:
    """Create Stripe Customer Portal session."""
    if not settings.STRIPE_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Payment system not configured",
        )

    if not current_user.stripe_customer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active subscription",
        )

    try:
        url = await BillingService.create_customer_portal_session(current_user, db)
        return PortalResponse(url=url)
    except stripe.error.StripeError as e:
        logger.error(f"Stripe error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Payment system error",
        )


@router.get("/usage", response_model=UsageResponse)
async def get_usage(
    current_user: CurrentUser,
    db: Database,
) -> UsageResponse:
    """Get current usage information."""
    usage_info = await UsageService.get_usage_info(current_user, db)
    return UsageResponse(**usage_info)


@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: Database,
    stripe_signature: str = Header(alias="Stripe-Signature"),
) -> dict:
    """Handle Stripe webhook events."""
    if not settings.STRIPE_WEBHOOK_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Webhook not configured",
        )

    payload = await request.body()

    try:
        event = stripe.Webhook.construct_event(
            payload,
            stripe_signature,
            settings.STRIPE_WEBHOOK_SECRET,
        )
    except stripe.error.SignatureVerificationError:
        logger.warning("Invalid webhook signature")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid signature",
        )

    # Idempotency check
    if await is_event_processed(event.id, db):
        logger.debug(f"Event {event.id} already processed")
        return {"status": "already_processed"}

    # Process event
    handler = WebhookHandler(db)
    await handler.handle(event)

    return {"status": "success"}
