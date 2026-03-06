from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.custodian import Custodian
from lhm_app.models.hold import Hold, HoldStatus
from lhm_app.models.hold_custodian import HoldCustodian, HoldCustodianStatus
from lhm_app.models.user import User
from lhm_app.schemas.dashboard import DashboardSummary, HoldOverview, OverdueCustodian

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> DashboardSummary:
    active_holds = db.query(Hold).filter(Hold.status == HoldStatus.ACTIVE).count()
    total_custodians = db.query(Custodian).count()

    active_hcs = (
        db.query(HoldCustodian)
        .join(Hold)
        .filter(Hold.status == HoldStatus.ACTIVE)
        .all()
    )
    total_hcs = len(active_hcs)
    acked = sum(1 for hc in active_hcs if hc.status == HoldCustodianStatus.ACKNOWLEDGED)
    rate = (acked / total_hcs * 100) if total_hcs > 0 else 0.0

    overdue = sum(
        1 for hc in active_hcs
        if hc.status in (HoldCustodianStatus.NOTIFIED, HoldCustodianStatus.OVERDUE)
    )

    return DashboardSummary(
        total_active_holds=active_holds,
        total_custodians=total_custodians,
        overall_acknowledgment_rate=round(rate, 1),
        overdue_count=overdue,
    )


@router.get("/holds-overview", response_model=list[HoldOverview])
def holds_overview(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[HoldOverview]:
    holds = db.query(Hold).filter(Hold.status == HoldStatus.ACTIVE).all()
    results = []
    for hold in holds:
        custodians = hold.hold_custodians
        count = len(custodians)
        acked = sum(1 for hc in custodians if hc.status == HoldCustodianStatus.ACKNOWLEDGED)
        rate = (acked / count * 100) if count > 0 else 0.0
        results.append(
            HoldOverview(
                hold_id=hold.id,
                matter_name=hold.matter_name,
                status=hold.status.value,
                custodian_count=count,
                acknowledged_count=acked,
                acknowledgment_rate=round(rate, 1),
            )
        )
    return results


@router.get("/overdue", response_model=list[OverdueCustodian])
def overdue_custodians(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[OverdueCustodian]:
    hcs = (
        db.query(HoldCustodian)
        .join(Hold)
        .filter(
            Hold.status == HoldStatus.ACTIVE,
            HoldCustodian.status.in_([
                HoldCustodianStatus.NOTIFIED,
                HoldCustodianStatus.OVERDUE,
            ]),
        )
        .all()
    )

    results = []
    for hc in hcs:
        results.append(
            OverdueCustodian(
                hold_id=hc.hold_id,
                matter_name=hc.hold.matter_name,
                custodian_id=hc.custodian_id,
                custodian_name=hc.custodian.full_name,
                custodian_email=hc.custodian.email,
                status=hc.status.value,
                notice_sent_at=hc.notice_sent_at.isoformat() if hc.notice_sent_at else None,
                reminder_count=hc.reminder_count,
            )
        )
    return results
