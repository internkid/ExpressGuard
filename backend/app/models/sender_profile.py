from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class SenderProfile(Base):
    __tablename__ = "sender_profiles"
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "sender_email",
            name="uq_sender_profiles_user_email",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    sender_email: Mapped[str] = mapped_column(
        String(320),
        index=True,
        nullable=False,
    )

    observation_count: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    centroid_vector: Mapped[list[float] | None] = mapped_column(
        JSON,
        nullable=True,
    )

    last_updated: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )