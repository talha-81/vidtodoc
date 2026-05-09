"""add_gpt_4o_mini

Revision ID: 1879160e543f
Revises: dd8bb25307b1
Create Date: 2026-02-14 11:15:00.000000

"""

from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "1879160e543f"
down_revision: Union[str, None] = "dd8bb25307b1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        INSERT INTO ai_models (id, name, description, provider, context_length, is_active, is_vision_capable, is_system_model)
        VALUES (
            'openai/gpt-4o-mini',
            'GPT-4o Mini',
            'OpenAI''s most cost-efficient small model (via OpenRouter)',
            'openrouter',
            128000,
            true,
            true,
            false
        ) ON CONFLICT (id) DO NOTHING;
    """)


def downgrade() -> None:
    op.execute("DELETE FROM ai_models WHERE id = 'openai/gpt-4o-mini'")
