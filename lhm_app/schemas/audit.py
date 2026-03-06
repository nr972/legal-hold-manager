from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timestamp: datetime
    actor_email: str
    action: str
    entity_type: str
    entity_id: int | None
    details: str
    ip_address: str
