from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lhm_app.database import Base


class HoldNotice(Base):
    __tablename__ = "hold_notices"

    id: Mapped[int] = mapped_column(primary_key=True)
    hold_id: Mapped[int] = mapped_column(ForeignKey("holds.id"), index=True)
    subject: Mapped[str] = mapped_column(String(500))
    body_template: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    hold: Mapped["Hold"] = relationship(back_populates="notices")

    def __repr__(self) -> str:
        return f"<HoldNotice(id={self.id}, hold_id={self.hold_id}, subject='{self.subject}')>"


from lhm_app.models.hold import Hold  # noqa: E402
