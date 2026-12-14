"""order checks

Revision ID: c766679d7d11
Revises: de67a4bf1c18
Create Date: 2026-12-14 16:28:45.491172

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c766679d7d11'
down_revision: Union[str, Sequence[str], None] = 'de67a4bf1c18'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_check_constraint(
        "ck_orders_status", "orders", "status IN ('pending', 'preparing', 'delivered', 'cancelled')"
    )
    op.create_check_constraint("ck_order_items_quantity", "order_items", "quantity > 0")


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("ck_order_items_quantity", "order_items", type_="check")
    op.drop_constraint("ck_orders_status", "orders", type_="check")
