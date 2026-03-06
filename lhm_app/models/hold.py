import enum
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lhm_app.database import Base


class HoldStatus(str, enum.Enum):
    ACTIVE = "active"
    RELEASED = "released"
    SUSPENDED = "suspended"


class Hold(Base):
    __tablename__ = "holds"

    id: Mapped[int] = mapped_column(primary_key=True)
    matter_name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    trigger_event: Mapped[str] = mapped_column(Text, default="")
    scope_data_types: Mapped[str] = mapped_column(Text, default="")
    scope_date_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    scope_date_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    scope_subject_matter: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[HoldStatus] = mapped_column(
        Enum(HoldStatus), default=HoldStatus.ACTIVE, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
    released_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Relationships
    hold_custodians: Mapped[list["HoldCustodian"]] = relationship(
        back_populates="hold", cascade="all, delete-orphan"
    )
    notices: Mapped[list["HoldNotice"]] = relationship(
        back_populates="hold", cascade="all, delete-orphan"
    )
    reminder_schedules: Mapped[list["ReminderSchedule"]] = relationship(
        back_populates="hold", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Hold(id={self.id}, matter='{self.matter_name}', status={self.status})>"


# Avoid circular imports - these are resolved at runtime by SQLAlchemy
from lhm_app.models.hold_custodian import HoldCustodian  # noqa: E402
from lhm_app.models.hold_notice import HoldNotice  # noqa: E402
from lhm_app.models.reminder_schedule import ReminderSchedule  # noqa: E402
