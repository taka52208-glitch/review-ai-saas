"""Initial schema

Revision ID: 0001
Revises: 
Create Date: 2026-01-03

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('email', sa.String(255), unique=True, nullable=False, index=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True, nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )

    # Create connected_accounts table
    op.create_table(
        'connected_accounts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('platform', sa.String(20), nullable=False),
        sa.Column('account_name', sa.String(255), nullable=False),
        sa.Column('external_account_id', sa.String(255), nullable=False),
        sa.Column('access_token', sa.Text(), nullable=False),
        sa.Column('refresh_token', sa.Text(), nullable=True),
        sa.Column('token_expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
    )
    op.create_unique_constraint('uq_connected_accounts_platform_external', 'connected_accounts', ['platform', 'external_account_id'])

    # Create reviews table
    op.create_table(
        'reviews',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('account_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('connected_accounts.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('platform', sa.String(20), nullable=False),
        sa.Column('external_id', sa.String(255), unique=True, nullable=False),
        sa.Column('author_name', sa.String(255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('star_rating', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(20), default='new', nullable=False, index=True),
        sa.Column('sentiment', sa.String(20), nullable=True),
        sa.Column('urgency', sa.String(20), nullable=True),
        sa.Column('risk_flag', sa.Boolean(), default=False, nullable=True),
        sa.Column('category', sa.String(50), nullable=True),
        sa.Column('posted_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('fetched_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('analyzed_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Create replies table
    op.create_table(
        'replies',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('review_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('reviews.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tone', sa.String(20), nullable=False),
        sa.Column('emoji_enabled', sa.Boolean(), default=False, nullable=False),
        sa.Column('status', sa.String(20), default='draft', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('posted_at', sa.DateTime(timezone=True), nullable=True),
    )

    # Create ai_generation_logs table
    op.create_table(
        'ai_generation_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('review_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('reviews.id', ondelete='CASCADE'), nullable=False, index=True),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('generated_replies', sa.JSON(), nullable=False),
        sa.Column('selected_index', sa.Integer(), nullable=True),
        sa.Column('model', sa.String(50), nullable=False),
        sa.Column('tokens_used', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table('ai_generation_logs')
    op.drop_table('replies')
    op.drop_table('reviews')
    op.drop_table('connected_accounts')
    op.drop_table('users')
