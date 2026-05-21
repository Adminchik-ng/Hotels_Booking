"""add unique email

Revision ID: 37e5ca897be8
Revises: ff1ed3f3885b
Create Date: 2026-02-08 20:19:13.482853

"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "37e5ca897be8"
down_revision: Union[str, Sequence[str], None] = "ff1ed3f3885b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_unique_constraint("uq_email_key", "users", ["email"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint("uq_email_key", "users", type_="unique")
