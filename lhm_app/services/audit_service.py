from sqlalchemy.orm import Session

from lhm_app.models.audit_log import AuditLog


def log_action(
    db: Session,
    actor_email: str,
    action: str,
    entity_type: str,
    entity_id: int | None = None,
    details: str = "{}",
    ip_address: str = "",
) -> AuditLog:
    entry = AuditLog(
        actor_email=actor_email,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
        ip_address=ip_address,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
