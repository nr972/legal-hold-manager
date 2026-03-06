import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.custodian import Custodian
from lhm_app.models.hold import Hold, HoldStatus
from lhm_app.models.hold_custodian import HoldCustodian
from lhm_app.models.user import User
from lhm_app.schemas.hold import AssignCustodiansRequest, HoldCreate, HoldResponse, HoldUpdate
from lhm_app.schemas.hold_custodian import HoldCustodianResponse
from lhm_app.services.audit_service import log_action
from lhm_app.services.hold_service import (
    create_hold,
    release_hold,
    suspend_hold,
    update_hold,
)

router = APIRouter(prefix="/holds", tags=["holds"])


def _get_hold_or_404(db: Session, hold_id: int) -> Hold:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")
    return hold


@router.post("", response_model=HoldResponse, status_code=status.HTTP_201_CREATED)
def create_hold_endpoint(
    hold_data: HoldCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldResponse:
    hold = create_hold(db, hold_data, admin.email)
    return HoldResponse.from_hold(hold)


@router.get("", response_model=list[HoldResponse])
def list_holds(
    status_filter: HoldStatus | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[HoldResponse]:
    query = db.query(Hold)
    if status_filter:
        query = query.filter(Hold.status == status_filter)
    holds = query.order_by(Hold.created_at.desc()).all()
    return [HoldResponse.from_hold(h) for h in holds]


@router.get("/{hold_id}", response_model=HoldResponse)
def get_hold(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldResponse:
    hold = _get_hold_or_404(db, hold_id)
    return HoldResponse.from_hold(hold)


@router.put("/{hold_id}", response_model=HoldResponse)
def update_hold_endpoint(
    hold_id: int,
    hold_data: HoldUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldResponse:
    hold = _get_hold_or_404(db, hold_id)
    hold = update_hold(db, hold, hold_data, admin.email)
    return HoldResponse.from_hold(hold)


@router.post("/{hold_id}/release", response_model=HoldResponse)
def release_hold_endpoint(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldResponse:
    _get_hold_or_404(db, hold_id)
    hold = release_hold(db, hold_id, admin.email)
    return HoldResponse.from_hold(hold)


@router.post("/{hold_id}/suspend", response_model=HoldResponse)
def suspend_hold_endpoint(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> HoldResponse:
    _get_hold_or_404(db, hold_id)
    hold = suspend_hold(db, hold_id, admin.email)
    return HoldResponse.from_hold(hold)


@router.post("/{hold_id}/custodians", response_model=list[HoldCustodianResponse])
def assign_custodians(
    hold_id: int,
    data: AssignCustodiansRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[HoldCustodianResponse]:
    hold = _get_hold_or_404(db, hold_id)
    results = []

    for cid in data.custodian_ids:
        custodian = db.query(Custodian).filter(Custodian.id == cid).first()
        if not custodian:
            raise HTTPException(status_code=404, detail=f"Custodian {cid} not found")

        existing = (
            db.query(HoldCustodian)
            .filter(HoldCustodian.hold_id == hold_id, HoldCustodian.custodian_id == cid)
            .first()
        )
        if existing:
            results.append(HoldCustodianResponse.from_hold_custodian(existing))
            continue

        hc = HoldCustodian(hold_id=hold_id, custodian_id=cid)
        db.add(hc)
        db.commit()
        db.refresh(hc)
        results.append(HoldCustodianResponse.from_hold_custodian(hc))

    log_action(
        db,
        actor_email=admin.email,
        action="assign_custodians",
        entity_type="hold",
        entity_id=hold.id,
        details=json.dumps({"custodian_ids": data.custodian_ids}),
    )

    return results


@router.delete("/{hold_id}/custodians/{custodian_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_custodian(
    hold_id: int,
    custodian_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> None:
    hc = (
        db.query(HoldCustodian)
        .filter(HoldCustodian.hold_id == hold_id, HoldCustodian.custodian_id == custodian_id)
        .first()
    )
    if not hc:
        raise HTTPException(status_code=404, detail="Custodian not assigned to this hold")
    db.delete(hc)
    db.commit()

    log_action(
        db,
        actor_email=admin.email,
        action="remove_custodian",
        entity_type="hold",
        entity_id=hold_id,
        details=json.dumps({"custodian_id": custodian_id}),
    )
