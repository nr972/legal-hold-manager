from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lhm_app.database import Base


class ReminderSchedule(Base):
    __tablename__ = "reminder_schedules"

    id: Mapped[int] = mapped_column(primary_key=True)
    hold_id: Mapped[int] = mapped_column(ForeignKey("holds.id"), index=True)
    frequency_days: Mapped[int] = mapped_column(Integer, default=7)
    next_run_at: Mapped[datetime] = mapped_column(DateTime)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    hold: Mapped["Hold"] = relationship(back_populates="reminder_schedules")

    def __repr__(self) -> str:
        return f"<ReminderSchedule(id={self.id}, hold_id={self.hold_id}, freq={self.frequency_days}d)>"


from lhm_app.models.hold import Hold  # noqa: E402
