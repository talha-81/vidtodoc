"""add_user_ai_settings_and_models

Revision ID: 51ed180e2ed7
Revises: a1b2c3d4e5f6
Create Date: 2026-02-13 16:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column

# revision identifiers, used by Alembic.
revision: str = "51ed180e2ed7"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create ai_models table
    op.create_table(
        "ai_models",
        sa.Column("id", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "context_length", sa.Integer(), nullable=False, server_default="4096"
        ),
        sa.Column("provider", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column(
            "is_vision_capable", sa.Boolean(), nullable=False, server_default="false"
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "is_system_model", sa.Boolean(), nullable=False, server_default="false"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_ai_models_id"), "ai_models", ["id"], unique=False)

    # 2. Create user_ai_settings table
    op.create_table(
        "user_ai_settings",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=True,
        ),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("openai_api_key_encrypted", sa.String(length=512), nullable=True),
        sa.Column("openai_base_url", sa.String(length=512), nullable=True),
        sa.Column("gpt_model", sa.String(length=100), nullable=True),
        sa.Column("whisper_model", sa.String(length=100), nullable=True),
        sa.Column("ai_model_id", sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["ai_model_id"],
            ["ai_models.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    # 3. Define table for bulk insert
    ai_models_table = table(
        "ai_models",
        column("id", sa.String),
        column("name", sa.String),
        column("description", sa.Text),
        column("provider", sa.String),
        column("context_length", sa.Integer),
        column("is_active", sa.Boolean),
        column("is_vision_capable", sa.Boolean),
        column("is_system_model", sa.Boolean),
    )

    # 4. Data to insert
    models_to_insert = [
        # OpenRouter Models (Custom Key)
        {
            "id": "anthropic/claude-3.5-sonnet",
            "name": "Claude 3.5 Sonnet",
            "description": "Anthropic's most intelligent model",
            "provider": "anthropic",
            "context_length": 200000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": False,
        },
        {
            "id": "google/gemini-3-pro-preview",
            "name": "Gemini 3 Pro Preview",
            "description": "Google's heavy reasoning model",
            "provider": "google",
            "context_length": 1000000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": False,
        },
        {
            "id": "openai/gpt-4o-2024-08-06",
            "name": "GPT-4o",
            "description": "OpenAI's high-intelligence flagship model",
            "provider": "openai",
            "context_length": 128000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": False,
        },
        {
            "id": "openai/gpt-4o-mini",
            "name": "GPT-4o Mini",
            "description": "OpenAI's efficient small model",
            "provider": "openai",
            "context_length": 128000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": False,
        },
        {
            "id": "google/gemini-3-flash-preview",
            "name": "Gemini 3 Flash Preview",
            "description": "Google's fastest light model",
            "provider": "google",
            "context_length": 1000000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": False,
        },
        # System OpenAI Models (Default Key)
        {
            "id": "gpt-4o-mini",
            "name": "GPT-4o Mini",
            "description": "OpenAI Default System Model",
            "provider": "openai",
            "context_length": 128000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": True,
        },
        {
            "id": "gpt-5.1",
            "name": "GPT-5.1",
            "description": "OpenAI High Performance",
            "provider": "openai",
            "context_length": 128000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": True,
        },
        {
            "id": "gpt-5.2",
            "name": "GPT-5.2",
            "description": "OpenAI Advanced Reasoning",
            "provider": "openai",
            "context_length": 128000,
            "is_active": True,
            "is_vision_capable": True,
            "is_system_model": True,
        },
    ]

    op.bulk_insert(ai_models_table, models_to_insert)


def downgrade() -> None:
    op.drop_table("user_ai_settings")
    op.drop_index(op.f("ix_ai_models_id"), table_name="ai_models")
    op.drop_table("ai_models")
