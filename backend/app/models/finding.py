from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False
    )

    code: Mapped[str] = mapped_column(String(100))

    category: Mapped[str] = mapped_column(String(100))

    severity: Mapped[int] = mapped_column(Integer)

    confidence: Mapped[float] = mapped_column(Float)

    rule_weight: Mapped[float] = mapped_column(Float)

    contribution: Mapped[float] = mapped_column(Float)

    evidence_text: Mapped[str] = mapped_column(Text)
