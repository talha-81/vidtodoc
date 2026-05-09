"""add_onboarding_fields

Revision ID: b0850d9eafc7
Revises: 9d97b30693a0
Create Date: 2026-01-20 10:50:18.712210

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b0850d9eafc7"
down_revision: Union[str, None] = "9d97b30693a0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Make username nullable (allow NULL during registration)
    op.alter_column(
        "users", "username", existing_type=sa.String(length=100), nullable=True
    )

    # Add new onboarding fields
    op.add_column(
        "users",
        sa.Column(
            "onboarding_completed", sa.Boolean(), nullable=False, server_default="false"
        ),
    )
    op.add_column(
        "users", sa.Column("primary_use_case", sa.String(length=100), nullable=True)
    )
    op.add_column(
        "users", sa.Column("video_types", sa.String(length=255), nullable=True)
    )
    op.add_column("users", sa.Column("user_role", sa.String(length=100), nullable=True))

    # Set existing verified users as already onboarded (and ensure they have usernames)
    op.execute("""
        UPDATE users 
        SET onboarding_completed = true 
        WHERE is_email_verified = true AND username IS NOT NULL
    """)


def downgrade() -> None:
    # Remove onboarding fields
    op.drop_column("users", "user_role")
    op.drop_column("users", "video_types")
    op.drop_column("users", "primary_use_case")
    op.drop_column("users", "onboarding_completed")

    # Make username non-nullable again
    op.alter_column(
        "users", "username", existing_type=sa.String(length=100), nullable=False
    )
