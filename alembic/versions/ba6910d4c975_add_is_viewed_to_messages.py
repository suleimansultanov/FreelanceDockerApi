"""add is viewed to messages

Revision ID: ba6910d4c975
Revises: 7a5b6a0f5bf4
Create Date: 2025-11-08 14:23:12.378627

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "ba6910d4c975"
down_revision: Union[str, None] = "7a5b6a0f5bf4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "messages",
        sa.Column("is_viewed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.alter_column("messages", "is_viewed", server_default=None)


def downgrade() -> None:
    op.drop_column("messages", "is_viewed")