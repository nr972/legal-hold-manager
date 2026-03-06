import json
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from lhm_app.models.hold import Hold
from lhm_app.models.hold_custodian import HoldCustodian, HoldCustodianStatus
from lhm_app.models.reminder_schedule import ReminderSchedule
from lhm_app.services.audit_service import log_action
from lhm_app.services.email_service import send_email


def create_reminder_schedule(
    db: Session,
    hold_id: int,
    frequency_days: int,
    actor_email: str,
) -> ReminderSchedule:
    reminder = ReminderSchedule(
        hold_id=hold_id,
        frequency_days=frequency_days,
        next_run_at=datetime.now(timezone.utc) + timedelta(days=frequency_days),
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)

    log_action(
        db,
        actor_email=actor_email,
        action="create_reminder_schedule",
        entity_type="reminder_schedule",
        entity_id=reminder.id,
        details=json.dumps({"hold_id": hold_id, "frequency_days": frequency_days}),
    )
    return reminder


def process_due_reminders(db: Session) -> int:
    now = datetime.now(timezone.utc)
    due_reminders = (
        db.query(ReminderSchedule)
        .filter(
            ReminderSchedule.is_active.is_(True),
            ReminderSchedule.next_run_at <= now,
        )
        .all()
    )

    total_sent = 0

    for reminder in due_reminders:
        hold = db.query(Hold).filter(Hold.id == reminder.hold_id).first()
        if not hold:
            continue

        non_acked = (
            db.query(HoldCustodian)
            .filter(
                HoldCustodian.hold_id == reminder.hold_id,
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
            total_sent += 1

        reminder.next_run_at = now + timedelta(days=reminder.frequency_days)
        db.commit()

    return total_sent
