from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReminderScheduleCreate(BaseModel):
    frequency_days: int = 7


class ReminderScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hold_id: int
    frequency_days: int
    next_run_at: datetime
    is_active: bool
    created_at: datetime
