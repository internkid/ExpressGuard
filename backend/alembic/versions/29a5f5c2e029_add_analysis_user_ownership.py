"""add analysis user ownership

Revision ID: 29a5f5c2e029
Revises: be98008e7a63
Create Date: 2026-09-15 10:52:56.542102

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "29a5f5c2e029"
down_revision: Union[str, Sequence[str], None] = "be98008e7a63"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # 1. Add the column temporarily as nullable so existing
    # analysis records can be assigned to an owner.
    op.add_column(
        "analyses",
        sa.Column("user_id", sa.Integer(), nullable=True),
    )

    # 2. Assign all existing analyses to the existing test user.
    connection = op.get_bind()

    user_id = connection.execute(
        sa.text(
            """
            SELECT id
            FROM users
            WHERE email = :email
            LIMIT 1
            """
        ),
        {"email": "auth-test@expressguard.local"},
    ).scalar_one_or_none()

    if user_id is None:
        raise RuntimeError(
            "Required user auth-test@expressguard.local was not found."
        )

    connection.execute(
        sa.text(
            """
            UPDATE analyses
            SET user_id = :user_id
            WHERE user_id IS NULL
            """
        ),
        {"user_id": user_id},
    )

    # 3. Make ownership mandatory.
    op.alter_column(
        "analyses",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    # 4. Add the foreign-key constraint.
    op.create_foreign_key(
        "fk_analyses_user_id_users",
        "analyses",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # 5. Add an index for efficient user-scoped queries.
    op.create_index(
        "ix_analyses_user_id",
        "analyses",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_index(
        "ix_analyses_user_id",
        table_name="analyses",
    )

    op.drop_constraint(
        "fk_analyses_user_id_users",
        "analyses",
        type_="foreignkey",
    )

    op.drop_column(
        "analyses",
        "user_id",
    )
