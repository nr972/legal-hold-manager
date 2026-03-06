import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from lhm_app.models.hold import Hold, HoldStatus
from lhm_app.schemas.hold import HoldCreate, HoldUpdate
from lhm_app.services.audit_service import log_action


def create_hold(db: Session, hold_data: HoldCreate, actor_email: str) -> Hold:
    hold = Hold(**hold_data.model_dump())
    db.add(hold)
    db.commit()
    db.refresh(hold)
    log_action(
        db,
        actor_email=actor_email,
        action="create_hold",
        entity_type="hold",
        entity_id=hold.id,
        details=json.dumps({"matter_name": hold.matter_name}),
    )
    return hold


def update_hold(db: Session, hold: Hold, hold_data: HoldUpdate, actor_email: str) -> Hold:
    update_fields = hold_data.model_dump(exclude_unset=True)
    for field, value in update_fields.items():
        setattr(hold, field, value)
    db.commit()
    db.refresh(hold)
    log_action(
        db,
        actor_email=actor_email,
        action="update_hold",
        entity_type="hold",
        entity_id=hold.id,
        details=json.dumps({"updated_fields": list(update_fields.keys())}),
    )
    return hold


def release_hold(db: Session, hold_id: int, actor_email: str) -> Hold:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise ValueError("Hold not found")
    hold.status = HoldStatus.RELEASED
    hold.released_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(hold)
    log_action(
        db,
        actor_email=actor_email,
        action="release_hold",
        entity_type="hold",
        entity_id=hold.id,
        details=json.dumps({"matter_name": hold.matter_name}),
    )
    return hold


def suspend_hold(db: Session, hold_id: int, actor_email: str) -> Hold:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise ValueError("Hold not found")
    hold.status = HoldStatus.SUSPENDED
    db.commit()
    db.refresh(hold)
    log_action(
        db,
        actor_email=actor_email,
        action="suspend_hold",
        entity_type="hold",
        entity_id=hold.id,
        details=json.dumps({"matter_name": hold.matter_name}),
    )
    return hold
