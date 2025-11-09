"""add contracts table

Revision ID: c9ad3e5b7c1c
Revises: 8f8d0bdc2d7a
Create Date: 2025-11-08 15:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "c9ad3e5b7c1c"
down_revision: Union[str, None] = "8f8d0bdc2d7a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "contracts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("task_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("freelancer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("hirer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["freelancer_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["hirer_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_contracts_task_id", "contracts", ["task_id"])
    op.create_index("ix_contracts_freelancer_id", "contracts", ["freelancer_id"])
    op.create_index("ix_contracts_hirer_id", "contracts", ["hirer_id"])


def downgrade() -> None:
    op.drop_index("ix_contracts_hirer_id", table_name="contracts")
    op.drop_index("ix_contracts_freelancer_id", table_name="contracts")
    op.drop_index("ix_contracts_task_id", table_name="contracts")
    op.drop_table("contracts")
