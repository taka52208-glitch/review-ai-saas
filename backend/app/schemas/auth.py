from pydantic import BaseModel

from app.schemas.user import UserResponse


class Token(BaseModel):
    """Token response schema."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenPayload(BaseModel):
    """Token payload schema."""

    sub: str
    exp: int
    type: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""

    refresh_token: str
