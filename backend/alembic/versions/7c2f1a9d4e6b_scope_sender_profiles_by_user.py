"""scope sender profiles by user

Revision ID: 7c2f1a9d4e6b
Revises: 26fddc8bb2d8
Create Date: 2026-10-02 00:32:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "7c2f1a9d4e6b"
down_revision: Union[str, Sequence[str], None] = "26fddc8bb2d8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "sender_profiles",
        sa.Column("user_id", sa.Integer(), nullable=True),
    )

    sender_expression = """
        lower(
            trim(
                both '<>' from
                CASE
                    WHEN position('<' IN em.from_addr) > 0
                    THEN split_part(em.from_addr, '<', 2)
                    ELSE em.from_addr
                END
            )
        )
    """

    op.execute(
        f"""
        WITH sender_owners AS (
            SELECT
                {sender_expression} AS sender_email,
                COUNT(DISTINCT a.user_id) AS owner_count
            FROM email_metadata em
            JOIN analyses a ON a.id = em.analysis_id
            GROUP BY {sender_expression}
        )
        DELETE FROM sender_profiles sp
        USING sender_owners so
        WHERE lower(sp.sender_email) = so.sender_email
          AND so.owner_count > 1
        """
    )
    op.execute(
        f"""
        WITH sender_owners AS (
            SELECT
                {sender_expression} AS sender_email,
                MIN(a.user_id) AS user_id,
                COUNT(DISTINCT a.user_id) AS owner_count
            FROM email_metadata em
            JOIN analyses a ON a.id = em.analysis_id
            GROUP BY {sender_expression}
        )
        DELETE FROM sender_profiles sp
        WHERE NOT EXISTS (
            SELECT 1
            FROM sender_owners so
            WHERE lower(sp.sender_email) = so.sender_email
              AND so.owner_count = 1
        )
        """
    )
    op.execute(
        f"""
        WITH sender_owners AS (
            SELECT
                {sender_expression} AS sender_email,
                MIN(a.user_id) AS user_id,
                COUNT(DISTINCT a.user_id) AS owner_count
            FROM email_metadata em
            JOIN analyses a ON a.id = em.analysis_id
            GROUP BY {sender_expression}
        )
        UPDATE sender_profiles sp
        SET user_id = so.user_id
        FROM sender_owners so
        WHERE lower(sp.sender_email) = so.sender_email
          AND so.owner_count = 1
        """
    )
    op.alter_column(
        "sender_profiles",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
    op.drop_index(
        "ix_sender_profiles_sender_email",
        table_name="sender_profiles",
    )
    op.create_index(
        "ix_sender_profiles_sender_email",
        "sender_profiles",
        ["sender_email"],
        unique=False,
    )
    op.create_index(
        "ix_sender_profiles_user_id",
        "sender_profiles",
        ["user_id"],
        unique=False,
    )
    op.create_foreign_key(
        "fk_sender_profiles_user_id_users",
        "sender_profiles",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_unique_constraint(
        "uq_sender_profiles_user_email",
        "sender_profiles",
        ["user_id", "sender_email"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_sender_profiles_user_email",
        "sender_profiles",
        type_="unique",
    )
    op.drop_constraint(
        "fk_sender_profiles_user_id_users",
        "sender_profiles",
        type_="foreignkey",
    )
    op.drop_index("ix_sender_profiles_user_id", table_name="sender_profiles")
    op.drop_index(
        "ix_sender_profiles_sender_email",
        table_name="sender_profiles",
    )
    op.create_index(
        "ix_sender_profiles_sender_email",
        "sender_profiles",
        ["sender_email"],
        unique=True,
    )
    op.drop_column("sender_profiles", "user_id")
