"""add api_base_url and api_key to agents

Revision ID: a1b2c3d4e5f6
Revises: e34c8564921b
Create Date: 2026-03-25
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f6'
down_revision = 'e34c8564921b'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('agents', sa.Column('api_base_url', sa.String(512), nullable=True))
    op.add_column('agents', sa.Column('api_key', sa.String(512), nullable=True))


def downgrade() -> None:
    op.drop_column('agents', 'api_key')
    op.drop_column('agents', 'api_base_url')
