from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class EmailMetadata(Base):
    __tablename__ = "email_metadata"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    from_addr: Mapped[str | None] = mapped_column(String(320))
    reply_to: Mapped[str | None] = mapped_column(String(320))
    return_path: Mapped[str | None] = mapped_column(String(320))
    subject: Mapped[str | None] = mapped_column(String(1000))
    date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    body_text: Mapped[str | None] = mapped_column(Text, nullable=True)
