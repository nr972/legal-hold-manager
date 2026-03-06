from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.simulated_email import SimulatedEmail
from lhm_app.models.user import User

router = APIRouter(prefix="/simulated-emails", tags=["simulated_emails"])


class SimulatedEmailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    to_email: str
    from_email: str
    subject: str
    body: str
    sent_at: datetime


@router.get("", response_model=list[SimulatedEmailResponse])
def list_simulated_emails(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[SimulatedEmailResponse]:
    emails = db.query(SimulatedEmail).order_by(SimulatedEmail.sent_at.desc()).all()
    return [SimulatedEmailResponse.model_validate(e) for e in emails]
