from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SubscriptionPlan(str, Enum):
    """Available subscription plans."""
    FREE = "free"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class SubscriptionStatus(str, Enum):
    """Subscription status."""
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"


class BillingPeriod(str, Enum):
    """Billing period."""
    MONTHLY = "monthly"
    YEARLY = "yearly"


# Plan configuration
PLAN_CONFIG = {
    SubscriptionPlan.FREE: {
        "name": "Free",
        "monthly_limit": 10,
        "price_monthly": None,
        "price_yearly": None,
        "features": ["月10回のAI返信生成", "1アカウント接続"],
    },
    SubscriptionPlan.PRO: {
        "name": "Pro",
        "monthly_limit": 500,
        "price_monthly": 2980,
        "price_yearly": 29800,
        "features": ["月500回のAI返信生成", "5アカウント接続", "優先サポート"],
    },
    SubscriptionPlan.ENTERPRISE: {
        "name": "Enterprise",
        "monthly_limit": None,  # Unlimited
        "price_monthly": 9800,
        "price_yearly": 98000,
        "features": ["無制限のAI返信生成", "無制限アカウント接続", "専用サポート", "カスタム設定"],
    },
}


class PlanInfo(BaseModel):
    """Plan information."""
    id: str
    name: str
    monthly_limit: int | None
    price_monthly: int | None
    price_yearly: int | None
    features: list[str]


class PlansResponse(BaseModel):
    """Plans list response."""
    plans: list[PlanInfo]


class CheckoutRequest(BaseModel):
    """Checkout session creation request."""
    plan_id: str = Field(..., pattern="^(pro|enterprise)$")
    billing_period: BillingPeriod


class CheckoutResponse(BaseModel):
    """Checkout session response."""
    checkout_url: str
    session_id: str


class SubscriptionResponse(BaseModel):
    """Subscription information response."""
    plan: SubscriptionPlan
    status: SubscriptionStatus
    current_period_end: datetime | None
    stripe_subscription_id: str | None

    class Config:
        from_attributes = True


class UsageResponse(BaseModel):
    """Usage information response."""
    used: int
    limit: int | None
    year_month: str
    percentage: float | None


class PortalResponse(BaseModel):
    """Customer portal URL response."""
    url: str
