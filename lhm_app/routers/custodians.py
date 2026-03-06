from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from lhm_app.auth import require_admin
from lhm_app.database import get_db
from lhm_app.models.custodian import Custodian
from lhm_app.models.user import User
from lhm_app.schemas.custodian import CustodianCreate, CustodianResponse, CustodianUpdate
from lhm_app.services.audit_service import log_action

router = APIRouter(prefix="/custodians", tags=["custodians"])


@router.post("", response_model=CustodianResponse, status_code=status.HTTP_201_CREATED)
def create_custodian(
    data: CustodianCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> CustodianResponse:
    existing = db.query(Custodian).filter(Custodian.email == data.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Custodian with this email already exists")

    custodian = Custodian(**data.model_dump())
    db.add(custodian)
    db.commit()
    db.refresh(custodian)

    log_action(db, admin.email, "create_custodian", "custodian", custodian.id)
    return CustodianResponse.model_validate(custodian)


@router.get("", response_model=list[CustodianResponse])
def list_custodians(
    search: str | None = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> list[CustodianResponse]:
    query = db.query(Custodian)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Custodian.first_name.ilike(pattern))
            | (Custodian.last_name.ilike(pattern))
            | (Custodian.email.ilike(pattern))
        )
    custodians = query.order_by(Custodian.last_name).all()
    return [CustodianResponse.model_validate(c) for c in custodians]


@router.get("/{custodian_id}", response_model=CustodianResponse)
def get_custodian(
    custodian_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> CustodianResponse:
    custodian = db.query(Custodian).filter(Custodian.id == custodian_id).first()
    if not custodian:
        raise HTTPException(status_code=404, detail="Custodian not found")
    return CustodianResponse.model_validate(custodian)


@router.put("/{custodian_id}", response_model=CustodianResponse)
def update_custodian(
    custodian_id: int,
    data: CustodianUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> CustodianResponse:
    custodian = db.query(Custodian).filter(Custodian.id == custodian_id).first()
    if not custodian:
        raise HTTPException(status_code=404, detail="Custodian not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(custodian, field, value)
    db.commit()
    db.refresh(custodian)

    log_action(db, admin.email, "update_custodian", "custodian", custodian.id)
    return CustodianResponse.model_validate(custodian)


@router.delete("/{custodian_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_custodian(
    custodian_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
) -> None:
    custodian = db.query(Custodian).filter(Custodian.id == custodian_id).first()
    if not custodian:
        raise HTTPException(status_code=404, detail="Custodian not found")
    db.delete(custodian)
    db.commit()

    log_action(db, admin.email, "delete_custodian", "custodian", custodian_id)
