from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.hold import Hold
from lhm_app.models.hold_notice import HoldNotice
from lhm_app.models.user import User
from lhm_app.schemas.hold_notice import HoldNoticeCreate, HoldNoticeResponse
from lhm_app.services.notice_service import create_and_send_notice

router = APIRouter(prefix="/holds/{hold_id}/notices", tags=["hold_notices"])


@router.post("", response_model=HoldNoticeResponse, status_code=status.HTTP_201_CREATED)
def create_notice(
    hold_id: int,
    data: HoldNoticeCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldNoticeResponse:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    notice = create_and_send_notice(
        db,
        hold_id=hold_id,
        subject=data.subject,
        body_template=data.body_template,
        actor_email=admin.email,
    )
    return HoldNoticeResponse.model_validate(notice)


@router.get("", response_model=list[HoldNoticeResponse])
def list_notices(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[HoldNoticeResponse]:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    notices = (
        db.query(HoldNotice)
        .filter(HoldNotice.hold_id == hold_id)
        .order_by(HoldNotice.created_at.desc())
        .all()
    )
    return [HoldNoticeResponse.model_validate(n) for n in notices]
