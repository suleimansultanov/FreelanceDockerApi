"""add drop_contract_dates

Revision ID: 4feb60036b21
Revises: c9ad3e5b7c1c
Create Date: 2025-11-08 22:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "4feb60036b21"
down_revision: Union[str, None] = "c9ad3e5b7c1c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.drop_column("contracts", "start_date")
    op.drop_column("contracts", "end_date")

def downgrade():
    op.add_column("contracts", sa.Column("start_date", sa.Date(), nullable=False))
    op.add_column("contracts", sa.Column("end_date", sa.Date(), nullable=True))