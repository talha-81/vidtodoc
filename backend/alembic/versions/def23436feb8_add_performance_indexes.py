"""add_performance_indexes

Revision ID: def23436feb8
Revises: 50af2db9bf55
Create Date: 2025-12-19 15:10:28.725759

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "def23436feb8"
down_revision: Union[str, None] = "50af2db9bf55"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Add performance indexes for optimized query patterns.

    Indexes added:
    - jobs: composite indexes for user_id+status, user_id+created_at
    - jobs: single indexes for created_at, completed_at
    - refresh_tokens: composite indexes for user_id+expires_at, user_id+is_revoked
    - refresh_tokens: single index for expires_at
    - token_blacklist: single index for expires_at
    """
    # Jobs table indexes
    op.create_index(
        "ix_jobs_user_id_status", "jobs", ["user_id", "status"], unique=False
    )
    op.create_index(
        "ix_jobs_user_id_created_at", "jobs", ["user_id", "created_at"], unique=False
    )
    op.create_index("ix_jobs_created_at", "jobs", ["created_at"], unique=False)
    op.create_index("ix_jobs_completed_at", "jobs", ["completed_at"], unique=False)

    # Refresh tokens table indexes
    op.create_index(
        "ix_refresh_tokens_user_id_expires_at",
        "refresh_tokens",
        ["user_id", "expires_at"],
        unique=False,
    )
    op.create_index(
        "ix_refresh_tokens_user_id_is_revoked",
        "refresh_tokens",
        ["user_id", "is_revoked"],
        unique=False,
    )
    op.create_index(
        "ix_refresh_tokens_expires_at", "refresh_tokens", ["expires_at"], unique=False
    )

    # Token blacklist table indexes
    op.create_index(
        "ix_token_blacklist_expires_at", "token_blacklist", ["expires_at"], unique=False
    )


def downgrade() -> None:
    """
    Remove performance indexes.
    """
    # Token blacklist table indexes
    op.drop_index("ix_token_blacklist_expires_at", table_name="token_blacklist")

    # Refresh tokens table indexes
    op.drop_index("ix_refresh_tokens_expires_at", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_user_id_is_revoked", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_user_id_expires_at", table_name="refresh_tokens")

    # Jobs table indexes
    op.drop_index("ix_jobs_completed_at", table_name="jobs")
    op.drop_index("ix_jobs_created_at", table_name="jobs")
    op.drop_index("ix_jobs_user_id_created_at", table_name="jobs")
    op.drop_index("ix_jobs_user_id_status", table_name="jobs")
