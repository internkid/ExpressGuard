from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class Rule(Base):
    __tablename__ = "rules"

    id: Mapped[int] = mapped_column(primary_key=True)

    code: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True
    )

    name: Mapped[str] = mapped_column(String(255))

    category: Mapped[str] = mapped_column(String(100))

    description: Mapped[str | None] = mapped_column(Text)

    weight: Mapped[float] = mapped_column(Float)

    enabled: Mapped[bool] = mapped_column(Boolean, default=True)

    version: Mapped[str] = mapped_column(String(50))

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )
