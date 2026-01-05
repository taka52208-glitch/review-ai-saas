from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, Database
from app.models.connected_account import ConnectedAccount
from app.schemas.account import (
    AutoReplySettingsResponse,
    AutoReplySettingsUpdate,
    ConnectedAccountCreate,
    ConnectedAccountResponse,
    OAuthStartResponse,
    Platform,
)

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.get("", response_model=list[ConnectedAccountResponse])
async def list_connected_accounts(
    current_user: CurrentUser,
    db: Database,
) -> list[ConnectedAccountResponse]:
    """List all connected accounts for the current user."""
    query = select(ConnectedAccount).where(ConnectedAccount.user_id == current_user.id)
    result = await db.execute(query)
    accounts = result.scalars().all()

    return [
        ConnectedAccountResponse(
            id=a.id,
            platform=Platform(a.platform),
            account_name=a.account_name,
            external_account_id=a.external_account_id,
            token_expires_at=a.token_expires_at,
            created_at=a.created_at,
            updated_at=a.updated_at,
            auto_reply_enabled=a.auto_reply_enabled,
            auto_reply_tone=a.auto_reply_tone,
            auto_reply_min_star=a.auto_reply_min_star,
        )
        for a in accounts
    ]


@router.get("/oauth/{platform}/start", response_model=OAuthStartResponse)
async def start_oauth(
    platform: Platform,
    current_user: CurrentUser,
) -> OAuthStartResponse:
    """Start OAuth flow for a platform.

    In production, this would generate proper OAuth URLs for each platform.
    """
    # Generate state for CSRF protection
    import secrets

    state = secrets.token_urlsafe(32)

    # Platform-specific OAuth URLs (mock for development)
    oauth_urls = {
        Platform.INSTAGRAM: f"https://api.instagram.com/oauth/authorize?state={state}",
        Platform.FACEBOOK: f"https://www.facebook.com/v18.0/dialog/oauth?state={state}",
        Platform.GOOGLE: f"https://accounts.google.com/o/oauth2/v2/auth?state={state}",
    }

    return OAuthStartResponse(
        auth_url=oauth_urls[platform],
        state=state,
    )


@router.post("", response_model=ConnectedAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_connected_account(
    account_data: ConnectedAccountCreate,
    current_user: CurrentUser,
    db: Database,
) -> ConnectedAccountResponse:
    """Create a new connected account (after OAuth callback).

    In production, this would be called after processing the OAuth callback.
    """
    # Check if account already exists
    existing_query = select(ConnectedAccount).where(
        ConnectedAccount.user_id == current_user.id,
        ConnectedAccount.platform == account_data.platform.value,
        ConnectedAccount.external_account_id == account_data.external_account_id,
    )
    existing_result = await db.execute(existing_query)
    existing = existing_result.scalar_one_or_none()

    if existing:
        # Update existing account tokens
        existing.access_token = account_data.access_token
        existing.refresh_token = account_data.refresh_token
        existing.token_expires_at = account_data.token_expires_at
        existing.account_name = account_data.account_name
        await db.commit()
        await db.refresh(existing)
        account = existing
    else:
        # Create new account
        account = ConnectedAccount(
            user_id=current_user.id,
            platform=account_data.platform.value,
            account_name=account_data.account_name,
            external_account_id=account_data.external_account_id,
            access_token=account_data.access_token,
            refresh_token=account_data.refresh_token,
            token_expires_at=account_data.token_expires_at,
        )
        db.add(account)
        await db.commit()
        await db.refresh(account)

    return ConnectedAccountResponse(
        id=account.id,
        platform=Platform(account.platform),
        account_name=account.account_name,
        external_account_id=account.external_account_id,
        token_expires_at=account.token_expires_at,
        created_at=account.created_at,
        updated_at=account.updated_at,
        auto_reply_enabled=account.auto_reply_enabled,
        auto_reply_tone=account.auto_reply_tone,
        auto_reply_min_star=account.auto_reply_min_star,
    )


@router.get("/{account_id}/auto-reply-settings", response_model=AutoReplySettingsResponse)
async def get_auto_reply_settings(
    account_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> AutoReplySettingsResponse:
    """Get auto-reply settings for an account."""
    query = select(ConnectedAccount).where(
        ConnectedAccount.id == account_id,
        ConnectedAccount.user_id == current_user.id,
    )
    result = await db.execute(query)
    account = result.scalar_one_or_none()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    return AutoReplySettingsResponse(
        auto_reply_enabled=account.auto_reply_enabled,
        auto_reply_tone=account.auto_reply_tone,
        auto_reply_min_star=account.auto_reply_min_star,
    )


@router.patch("/{account_id}/auto-reply-settings", response_model=AutoReplySettingsResponse)
async def update_auto_reply_settings(
    account_id: UUID,
    settings: AutoReplySettingsUpdate,
    current_user: CurrentUser,
    db: Database,
) -> AutoReplySettingsResponse:
    """Update auto-reply settings for an account."""
    query = select(ConnectedAccount).where(
        ConnectedAccount.id == account_id,
        ConnectedAccount.user_id == current_user.id,
    )
    result = await db.execute(query)
    account = result.scalar_one_or_none()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    # Update only provided fields
    if settings.auto_reply_enabled is not None:
        account.auto_reply_enabled = settings.auto_reply_enabled
    if settings.auto_reply_tone is not None:
        account.auto_reply_tone = settings.auto_reply_tone
    if settings.auto_reply_min_star is not None:
        account.auto_reply_min_star = settings.auto_reply_min_star

    await db.commit()
    await db.refresh(account)

    return AutoReplySettingsResponse(
        auto_reply_enabled=account.auto_reply_enabled,
        auto_reply_tone=account.auto_reply_tone,
        auto_reply_min_star=account.auto_reply_min_star,
    )


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_connected_account(
    account_id: UUID,
    current_user: CurrentUser,
    db: Database,
) -> None:
    """Disconnect an account."""
    query = select(ConnectedAccount).where(
        ConnectedAccount.id == account_id,
        ConnectedAccount.user_id == current_user.id,
    )
    result = await db.execute(query)
    account = result.scalar_one_or_none()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    await db.delete(account)
    await db.commit()
