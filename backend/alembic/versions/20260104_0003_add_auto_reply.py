"""Add auto-reply settings

Revision ID: 0003
Revises: 0002
Create Date: 2026-01-04

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0003'
down_revision: Union[str, None] = '0002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add auto-reply settings to connected_accounts
    op.add_column('connected_accounts', sa.Column('auto_reply_enabled', sa.Boolean(), server_default='false', nullable=False))
    op.add_column('connected_accounts', sa.Column('auto_reply_tone', sa.String(20), server_default='polite', nullable=False))
    op.add_column('connected_accounts', sa.Column('auto_reply_min_star', sa.Integer(), server_default='4', nullable=False))

    # Add is_auto_generated flag to replies
    op.add_column('replies', sa.Column('is_auto_generated', sa.Boolean(), server_default='false', nullable=False))


def downgrade() -> None:
    op.drop_column('replies', 'is_auto_generated')
    op.drop_column('connected_accounts', 'auto_reply_min_star')
    op.drop_column('connected_accounts', 'auto_reply_tone')
    op.drop_column('connected_accounts', 'auto_reply_enabled')
