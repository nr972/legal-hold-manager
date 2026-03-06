from datetime import datetime

from pydantic import BaseModel, ConfigDict

from lhm_app.models.hold_custodian import HoldCustodianStatus


class HoldCustodianResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hold_id: int
    custodian_id: int
    status: HoldCustodianStatus
    notice_sent_at: datetime | None
    acknowledged_at: datetime | None
    reminder_count: int
    created_at: datetime
    custodian_name: str = ""
    custodian_email: str = ""

    @classmethod
    def from_hold_custodian(cls, hc) -> "HoldCustodianResponse":
        return cls(
            id=hc.id,
            hold_id=hc.hold_id,
            custodian_id=hc.custodian_id,
            status=hc.status,
            notice_sent_at=hc.notice_sent_at,
            acknowledged_at=hc.acknowledged_at,
            reminder_count=hc.reminder_count,
            created_at=hc.created_at,
            custodian_name=hc.custodian.full_name,
            custodian_email=hc.custodian.email,
        )
