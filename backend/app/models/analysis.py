from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class Analysis(Base):
    __tablename__ = "analyses"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "sha256",
            name="uq_analyses_user_sha256",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    sha256: Mapped[str] = mapped_column(
        String(64),
        index=True,
        nullable=False,
    )

    score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    risk_band: Mapped[str] = mapped_column(
        String(20),
        default="Low",
        nullable=False,
    )

    rule_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )