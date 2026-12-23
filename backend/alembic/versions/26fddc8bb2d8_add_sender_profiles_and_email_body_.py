"""add sender profiles and email body storage

Revision ID: 26fddc8bb2d8
Revises: 5b4e6748f449
Create Date: 2026-09-30 02:34:23.783589

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '26fddc8bb2d8'
down_revision: Union[str, Sequence[str], None] = '5b4e6748f449'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    op.add_column(
        "email_metadata",
        sa.Column("body_text", sa.Text(), nullable=True),
    )

    op.create_table(
        "sender_profiles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sender_email", sa.String(length=320), nullable=False),
        sa.Column("observation_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("centroid_vector", sa.JSON(), nullable=True),
        sa.Column("last_updated", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_sender_profiles_sender_email",
        "sender_profiles",
        ["sender_email"],
        unique=True,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        "ix_sender_profiles_sender_email",
        table_name="sender_profiles",
    )

    op.drop_table("sender_profiles")

    op.drop_column("email_metadata", "body_text")