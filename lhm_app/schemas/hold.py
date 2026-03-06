from datetime import date, datetime

from pydantic import BaseModel, ConfigDict

from lhm_app.models.hold import HoldStatus


class HoldCreate(BaseModel):
    matter_name: str
    description: str = ""
    trigger_event: str = ""
    scope_data_types: str = ""
    scope_date_start: date | None = None
    scope_date_end: date | None = None
    scope_subject_matter: str = ""


class AssignCustodiansRequest(BaseModel):
    custodian_ids: list[int]


class HoldUpdate(BaseModel):
    matter_name: str | None = None
    description: str | None = None
    trigger_event: str | None = None
    scope_data_types: str | None = None
    scope_date_start: date | None = None
    scope_date_end: date | None = None
    scope_subject_matter: str | None = None


class HoldResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    matter_name: str
    description: str
    trigger_event: str
    scope_data_types: str
    scope_date_start: date | None
    scope_date_end: date | None
    scope_subject_matter: str
    status: HoldStatus
    created_at: datetime
    updated_at: datetime
    released_at: datetime | None
    custodian_count: int = 0
    acknowledgment_rate: float = 0.0

    @classmethod
    def from_hold(cls, hold) -> "HoldResponse":
        custodians = hold.hold_custodians
        count = len(custodians)
        acked = sum(1 for hc in custodians if hc.status.value == "acknowledged")
        rate = (acked / count * 100) if count > 0 else 0.0
        return cls(
            id=hold.id,
            matter_name=hold.matter_name,
            description=hold.description,
            trigger_event=hold.trigger_event,
            scope_data_types=hold.scope_data_types,
            scope_date_start=hold.scope_date_start,
            scope_date_end=hold.scope_date_end,
            scope_subject_matter=hold.scope_subject_matter,
            status=hold.status,
            created_at=hold.created_at,
            updated_at=hold.updated_at,
            released_at=hold.released_at,
            custodian_count=count,
            acknowledgment_rate=rate,
        )
