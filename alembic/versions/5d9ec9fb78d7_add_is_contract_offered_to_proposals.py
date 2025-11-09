"""add is_contract_offered to proposals

Revision ID: 5d9ec9fb78d7
Revises: 4feb60036b21
Create Date: 2025-11-08 22:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "5d9ec9fb78d7"
down_revision: Union[str, None] = "4feb60036b21"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "proposals",
        sa.Column("is_contract_offered", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.alter_column("proposals", "is_contract_offered", server_default=None)


def downgrade() -> None:
    op.drop_column("proposals", "is_contract_offered")
