"""add role check

Revision ID: de67a4bf1c18
Revises: cdbcd69bc92e
Create Date: 2026-12-14 16:17:16.313768

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'de67a4bf1c18'
down_revision: Union[str, Sequence[str], None] = 'cdbcd69bc92e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_check_constraint("ck_users_role", "users", "role IN ('customer', 'admin')")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_users_role", "users", type_="check")
