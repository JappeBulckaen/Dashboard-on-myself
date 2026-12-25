"""Store editable KPI labels on user-owned goals.

Revision ID: 20261225_02
Revises: 20261225_01
Create Date: 2026-12-25
"""
from alembic import op
import sqlalchemy as sa

revision = "20261225_02"
down_revision = "20261225_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("goals", sa.Column("display_name", sa.String(length=200), nullable=True))
    op.add_column("goals", sa.Column("unit", sa.String(length=50), nullable=True))


def downgrade() -> None:
    op.drop_column("goals", "unit")
    op.drop_column("goals", "display_name")
