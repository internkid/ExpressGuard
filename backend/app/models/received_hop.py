from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class ReceivedHop(Base):
    __tablename__ = "received_hops"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False
    )

    hop_index: Mapped[int] = mapped_column(Integer)

    delay_seconds: Mapped[float | None] = mapped_column(Float)

    parsed_from: Mapped[str | None] = mapped_column(String(500))

    parsed_by: Mapped[str | None] = mapped_column(String(500))

    timestamp: Mapped[datetime | None] = mapped_column(DateTime)
