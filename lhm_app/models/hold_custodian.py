import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lhm_app.database import Base


class HoldCustodianStatus(str, enum.Enum):
    PENDING = "pending"
    NOTIFIED = "notified"
    ACKNOWLEDGED = "acknowledged"
    OVERDUE = "overdue"


class HoldCustodian(Base):
    __tablename__ = "hold_custodians"

    id: Mapped[int] = mapped_column(primary_key=True)
    hold_id: Mapped[int] = mapped_column(ForeignKey("holds.id"), index=True)
    custodian_id: Mapped[int] = mapped_column(ForeignKey("custodians.id"), index=True)
    status: Mapped[HoldCustodianStatus] = mapped_column(
        Enum(HoldCustodianStatus), default=HoldCustodianStatus.PENDING
    )
    notice_sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    reminder_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    hold: Mapped["Hold"] = relationship(back_populates="hold_custodians")
    custodian: Mapped["Custodian"] = relationship(back_populates="hold_custodians")

    def __repr__(self) -> str:
        return f"<HoldCustodian(hold_id={self.hold_id}, custodian_id={self.custodian_id}, status={self.status})>"


from lhm_app.models.hold import Hold  # noqa: E402
from lhm_app.models.custodian import Custodian  # noqa: E402
