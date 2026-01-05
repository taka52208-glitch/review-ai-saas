from datetime import datetime
from uuid import UUID
from enum import Enum

from pydantic import BaseModel


class Platform(str, Enum):
    """Supported platforms."""

    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    GOOGLE = "google"


class ConnectedAccountBase(BaseModel):
    """Base connected account schema."""

    platform: Platform
    account_name: str


class ConnectedAccountCreate(ConnectedAccountBase):
    """Schema for creating a connected account (OAuth callback)."""

    external_account_id: str
    access_token: str
    refresh_token: str | None = None
    token_expires_at: datetime | None = None


class ConnectedAccountResponse(ConnectedAccountBase):
    """Schema for connected account response."""

    id: UUID
    external_account_id: str
    token_expires_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    auto_reply_enabled: bool = False
    auto_reply_tone: str = "polite"
    auto_reply_min_star: int = 4

    class Config:
        from_attributes = True


class OAuthStartResponse(BaseModel):
    """Response for OAuth start endpoint."""

    auth_url: str
    state: str


class AutoReplySettingsUpdate(BaseModel):
    """Schema for updating auto-reply settings."""

    auto_reply_enabled: bool | None = None
    auto_reply_tone: str | None = None
    auto_reply_min_star: int | None = None


class AutoReplySettingsResponse(BaseModel):
    """Schema for auto-reply settings response."""

    auto_reply_enabled: bool
    auto_reply_tone: str
    auto_reply_min_star: int

    class Config:
        from_attributes = True
