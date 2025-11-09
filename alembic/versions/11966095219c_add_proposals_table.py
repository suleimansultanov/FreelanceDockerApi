"""add proposals table

Revision ID: 11966095219c
Revises: 46b4ce207906
Create Date: 2025-11-08 15:10:00.000000
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "11966095219c"
down_revision: Union[str, None] = "46b4ce207906"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "proposals",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("task_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("sender_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("receiver_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cover_letter", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.ForeignKeyConstraint(["task_id"], ["tasks.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["sender_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["receiver_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_proposals_task_id", "proposals", ["task_id"])
    op.create_index("ix_proposals_sender_id", "proposals", ["sender_id"])
    op.create_index("ix_proposals_receiver_id", "proposals", ["receiver_id"])


def downgrade() -> None:
    op.drop_index("ix_proposals_receiver_id", table_name="proposals")
    op.drop_index("ix_proposals_sender_id", table_name="proposals")
    op.drop_index("ix_proposals_task_id", table_name="proposals")
    op.drop_table("proposals")