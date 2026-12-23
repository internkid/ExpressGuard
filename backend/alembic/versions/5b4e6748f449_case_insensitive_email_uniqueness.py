"""case insensitive email uniqueness

Revision ID: 5b4e6748f449
Revises: 89eb793c048e
Create Date: 2026-09-30 01:54:23.808174

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5b4e6748f449'
down_revision: Union[str, Sequence[str], None] = '89eb793c048e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.execute(
        "CREATE UNIQUE INDEX uq_users_email_lower "
        "ON users (lower(email))"
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.execute("DROP INDEX uq_users_email_lower")