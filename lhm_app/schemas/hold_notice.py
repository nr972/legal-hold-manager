from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HoldNoticeCreate(BaseModel):
    subject: str
    body_template: str


class HoldNoticeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    hold_id: int
    subject: str
    body_template: str
    created_at: datetime
