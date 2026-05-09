"""add_referral_source_column

Revision ID: a1b2c3d4e5f6
Revises: f0b8580a6672
Create Date: 2026-02-03 10:55:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, None] = "51aeaea950bb"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add referral_source column to users table."""
    op.add_column(
        "users", sa.Column("referral_source", sa.String(length=255), nullable=True)
    )


def downgrade() -> None:
    """Remove referral_source column from users table."""
    op.drop_column("users", "referral_source")
