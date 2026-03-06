import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from lhm_app.auth import get_current_user
from lhm_app.database import get_db
from lhm_app.models.hold import Hold, HoldStatus
from lhm_app.models.hold_custodian import HoldCustodian, HoldCustodianStatus
from lhm_app.models.user import User, UserRole
from lhm_app.schemas.hold_custodian import HoldCustodianResponse
from lhm_app.services.audit_service import log_action

router = APIRouter(tags=["acknowledgments"])


@router.post("/acknowledge/{hold_id}", response_model=HoldCustodianResponse)
def acknowledge_hold(
    hold_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> HoldCustodianResponse:
    if current_user.role != UserRole.CUSTODIAN or not current_user.custodian_id:
        raise HTTPException(status_code=403, detail="Only custodians can acknowledge holds")

    hc = (
        db.query(HoldCustodian)
        .filter(
            HoldCustodian.hold_id == hold_id,
            HoldCustodian.custodian_id == current_user.custodian_id,
        )
        .first()
    )
    if not hc:
        raise HTTPException(status_code=404, detail="You are not assigned to this hold")

    hc.status = HoldCustodianStatus.ACKNOWLEDGED
    hc.acknowledged_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(hc)

    log_action(
        db,
        actor_email=current_user.email,
        action="acknowledge_hold",
        entity_type="hold_custodian",
        entity_id=hc.id,
        details=json.dumps({"hold_id": hold_id}),
    )

    return HoldCustodianResponse.from_hold_custodian(hc)


@router.get("/my-holds", response_model=list[HoldCustodianResponse])
def my_holds(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[HoldCustodianResponse]:
    if current_user.role != UserRole.CUSTODIAN or not current_user.custodian_id:
        raise HTTPException(status_code=403, detail="Only custodians can view their holds")

    hold_custodians = (
        db.query(HoldCustodian)
        .join(Hold)
        .filter(
            HoldCustodian.custodian_id == current_user.custodian_id,
            Hold.status == HoldStatus.ACTIVE,
        )
        .all()
    )

    return [HoldCustodianResponse.from_hold_custodian(hc) for hc in hold_custodians]
