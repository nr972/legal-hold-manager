import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.hold import Hold
from lhm_app.models.hold_custodian import HoldCustodian, HoldCustodianStatus
from lhm_app.models.reminder_schedule import ReminderSchedule
from lhm_app.models.user import User
from lhm_app.schemas.reminder import ReminderScheduleCreate, ReminderScheduleResponse
from lhm_app.services.audit_service import log_action
from lhm_app.services.email_service import send_email
from lhm_app.services.reminder_service import (
    create_reminder_schedule,
    process_due_reminders,
)

router = APIRouter(tags=["reminders"])


@router.post(
    "/holds/{hold_id}/reminders",
    response_model=ReminderScheduleResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_reminder(
    hold_id: int,
    data: ReminderScheduleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> ReminderScheduleResponse:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    reminder = create_reminder_schedule(db, hold_id, data.frequency_days, admin.email)
    return ReminderScheduleResponse.model_validate(reminder)


@router.get("/holds/{hold_id}/reminders", response_model=list[ReminderScheduleResponse])
def list_reminders(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[ReminderScheduleResponse]:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    reminders = (
        db.query(ReminderSchedule)
        .filter(ReminderSchedule.hold_id == hold_id)
        .order_by(ReminderSchedule.created_at.desc())
        .all()
    )
    return [ReminderScheduleResponse.model_validate(r) for r in reminders]


@router.put("/reminders/{reminder_id}", response_model=ReminderScheduleResponse)
def update_reminder(
    reminder_id: int,
    data: ReminderScheduleCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> ReminderScheduleResponse:
    reminder = db.query(ReminderSchedule).filter(ReminderSchedule.id == reminder_id).first()
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder schedule not found")

    reminder.frequency_days = data.frequency_days
    db.commit()
    db.refresh(reminder)

    log_action(
        db,
        actor_email=admin.email,
        action="update_reminder",
        entity_type="reminder_schedule",
        entity_id=reminder.id,
        details=json.dumps({"frequency_days": data.frequency_days}),
    )
    return ReminderScheduleResponse.model_validate(reminder)


@router.post("/reminders/process")
def process_reminders(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> dict:
    count = process_due_reminders(db)
    return {"reminders_sent": count}


@router.post("/holds/{hold_id}/remind")
def send_immediate_reminder(
    hold_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> dict:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise HTTPException(status_code=404, detail="Hold not found")

    non_acked = (
        db.query(HoldCustodian)
        .filter(
            HoldCustodian.hold_id == hold_id,
            HoldCustodian.status != HoldCustodianStatus.ACKNOWLEDGED,
        )
        .all()
    )

    for hc in non_acked:
        custodian = hc.custodian
        send_email(
            db,
            to_email=custodian.email,
            subject=f"Reminder: Legal Hold - {hold.matter_name}",
            body=(
                f"Dear {custodian.full_name},\n\n"
                f"This is a reminder that you have an outstanding legal hold "
                f"for matter: {hold.matter_name}.\n\n"
                f"Please acknowledge this hold at your earliest convenience."
            ),
        )
        hc.reminder_count += 1

    db.commit()

    log_action(
        db,
        actor_email=admin.email,
        action="send_immediate_reminder",
        entity_type="hold",
        entity_id=hold_id,
        details=json.dumps({"custodians_reminded": len(non_acked)}),
    )

    return {"reminders_sent": len(non_acked)}
