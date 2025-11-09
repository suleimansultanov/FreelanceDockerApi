"""add is_contract_accepted to contracts

Revision ID: 3e64b1bf5c1e
Revises: 5d9ec9fb78d7
Create Date: 2025-11-08 22:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "3e64b1bf5c1e"
down_revision: Union[str, None] = "5d9ec9fb78d7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "contracts",
        sa.Column("is_contract_accepted", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.alter_column("contracts", "is_contract_accepted", server_default=None)


def downgrade() -> None:
    op.drop_column("contracts", "is_contract_accepted")
