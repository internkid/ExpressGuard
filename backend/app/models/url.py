from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class URL(Base):
    __tablename__ = "urls"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False
    )

    url: Mapped[str] = mapped_column(String(4000))

    normalized_domain: Mapped[str | None] = mapped_column(String(255))

    is_obfuscated: Mapped[bool] = mapped_column(default=False)

    lookalike_score: Mapped[float] = mapped_column(Float, default=0.0)
