"""Pytest configuration and fixtures."""

import uuid
from datetime import datetime, timezone
from typing import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, get_password_hash
from app.db.base import Base, get_db
from app.main import app
from app.models.connected_account import ConnectedAccount
from app.models.reply import Reply
from app.models.review import Review
from app.models.user import User

# Test database URL (SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="function")
async def async_engine():
    """Create async engine for testing."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        echo=False,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(async_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create database session for testing."""
    async_session_factory = async_sessionmaker(
        async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )

    async with async_session_factory() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with overridden database dependency."""

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user."""
    user = User(
        id=uuid.uuid4(),
        email="test@example.com",
        name="Test User",
        password_hash=get_password_hash("testpass123"),
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    """Create authorization headers for test user."""
    token = create_access_token(data={"sub": str(test_user.id)})
    return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture(scope="function")
async def test_account(db_session: AsyncSession, test_user: User) -> ConnectedAccount:
    """Create a test connected account."""
    account = ConnectedAccount(
        id=uuid.uuid4(),
        user_id=test_user.id,
        platform="google",
        account_name="Test Store",
        external_account_id="accounts/123/locations/456",
        access_token="test_token",
        refresh_token="test_refresh_token",
        token_expires_at=datetime.now(timezone.utc),
    )
    db_session.add(account)
    await db_session.commit()
    await db_session.refresh(account)
    return account


@pytest_asyncio.fixture(scope="function")
async def test_review(db_session: AsyncSession, test_account: ConnectedAccount) -> Review:
    """Create a test review."""
    review = Review(
        id=uuid.uuid4(),
        account_id=test_account.id,
        platform="google",
        external_id=f"review-{uuid.uuid4().hex[:8]}",
        author_name="Test Author",
        content="This is a test review. Great service!",
        star_rating=5,
        status="new",
        sentiment="normal",
        urgency="low",
        risk_flag=False,
        category="service",
        posted_at=datetime.now(timezone.utc),
        fetched_at=datetime.now(timezone.utc),
        analyzed_at=datetime.now(timezone.utc),
    )
    db_session.add(review)
    await db_session.commit()
    await db_session.refresh(review)
    return review


@pytest_asyncio.fixture(scope="function")
async def test_reply(db_session: AsyncSession, test_review: Review) -> Reply:
    """Create a test reply."""
    reply = Reply(
        id=uuid.uuid4(),
        review_id=test_review.id,
        content="Thank you for your feedback!",
        tone="polite",
        emoji_enabled=False,
        status="draft",
    )
    db_session.add(reply)
    await db_session.commit()
    await db_session.refresh(reply)
    return reply
