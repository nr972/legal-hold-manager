import json
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from lhm_app.models.hold import Hold
from lhm_app.models.hold_custodian import HoldCustodian, HoldCustodianStatus
from lhm_app.models.hold_notice import HoldNotice
from lhm_app.services.audit_service import log_action
from lhm_app.services.email_service import send_email


def create_and_send_notice(
    db: Session,
    hold_id: int,
    subject: str,
    body_template: str,
    actor_email: str,
) -> HoldNotice:
    hold = db.query(Hold).filter(Hold.id == hold_id).first()
    if not hold:
        raise ValueError("Hold not found")

    notice = HoldNotice(
        hold_id=hold_id,
        subject=subject,
        body_template=body_template,
    )
    db.add(notice)
    db.commit()
    db.refresh(notice)

    hold_custodians = (
        db.query(HoldCustodian).filter(HoldCustodian.hold_id == hold_id).all()
    )

    for hc in hold_custodians:
        custodian = hc.custodian
        body = body_template.replace("{{custodian_name}}", custodian.full_name)
        body = body.replace("{{matter_name}}", hold.matter_name)

        send_email(db, to_email=custodian.email, subject=subject, body=body)

        hc.status = HoldCustodianStatus.NOTIFIED
        hc.notice_sent_at = datetime.now(timezone.utc)

    db.commit()

    log_action(
        db,
        actor_email=actor_email,
        action="send_notice",
        entity_type="hold_notice",
        entity_id=notice.id,
        details=json.dumps({
            "hold_id": hold_id,
            "custodians_notified": len(hold_custodians),
        }),
    )

    return notice
