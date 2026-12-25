"""Add Auth0 identity mapping to users.

Revision ID: 20261225_01
Revises: 20261028_01
Create Date: 2026-12-25
"""
from alembic import op
import sqlalchemy as sa

revision = "20261225_01"
down_revision = "20261028_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("users", "email", existing_type=sa.String(length=255), nullable=True)
    op.add_column("users", sa.Column("auth0_issuer", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("auth0_subject", sa.String(length=255), nullable=True))
    op.create_unique_constraint(
        "uq_users_auth0_identity", "users", ["auth0_issuer", "auth0_subject"]
    )


def downgrade() -> None:
    bind = op.get_bind()
    null_email_count = bind.execute(
        sa.text("SELECT count(*) FROM users WHERE email IS NULL")
    ).scalar_one()
    if null_email_count:
        raise RuntimeError(
            "Cannot restore users.email to NOT NULL while accounts without email exist"
        )
    op.drop_constraint("uq_users_auth0_identity", "users", type_="unique")
    op.drop_column("users", "auth0_subject")
    op.drop_column("users", "auth0_issuer")
    op.alter_column("users", "email", existing_type=sa.String(length=255), nullable=False)
