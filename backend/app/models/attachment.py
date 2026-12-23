from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.base import Base


class Attachment(Base):
    __tablename__ = "attachments"

    id: Mapped[int] = mapped_column(primary_key=True)

    analysis_id: Mapped[int] = mapped_column(
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False
    )

    filename: Mapped[str | None] = mapped_column(String(500))

    mime_type: Mapped[str | None] = mapped_column(String(255))

    sha256: Mapped[str | None] = mapped_column(String(64))

    size_bytes: Mapped[int | None] = mapped_column(Integer)

    is_active_content: Mapped[bool] = mapped_column(Boolean, default=False)

    double_ext: Mapped[bool] = mapped_column(Boolean, default=False)
