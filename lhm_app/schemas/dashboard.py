from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_active_holds: int
    total_custodians: int
    overall_acknowledgment_rate: float
    overdue_count: int


class HoldOverview(BaseModel):
    hold_id: int
    matter_name: str
    status: str
    custodian_count: int
    acknowledged_count: int
    acknowledgment_rate: float


class OverdueCustodian(BaseModel):
    hold_id: int
    matter_name: str
    custodian_id: int
    custodian_name: str
    custodian_email: str
    status: str
    notice_sent_at: str | None
    reminder_count: int
