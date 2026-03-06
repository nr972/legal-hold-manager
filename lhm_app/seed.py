"""Seed the database with sample data from data/sample/ JSON files."""

import json
import logging
from datetime import date, datetime, timezone
from pathlib import Path

from lhm_app.auth import hash_password
from lhm_app.database import Base, SessionLocal, engine
from lhm_app.models import (
    Custodian,
    Hold,
    HoldCustodian,
    HoldStatus,
    User,
    UserRole,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"


def _load_json(filename: str) -> list[dict]:
    path = SAMPLE_DIR / filename
    with open(path) as f:
        return json.load(f)


def seed() -> None:
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Skip if already seeded
        if db.query(Custodian).first() is not None:
            logger.info("Database already contains data — skipping seed.")
            return

        # --- Custodians ---
        custodians_data = _load_json("custodians.json")
        email_to_custodian: dict[str, Custodian] = {}
        for c in custodians_data:
            custodian = Custodian(**c)
            db.add(custodian)
            db.flush()
            email_to_custodian[custodian.email] = custodian
        logger.info("Seeded %d custodians.", len(custodians_data))

        # --- Users ---
        users_data = _load_json("users.json")
        for u in users_data:
            custodian_id = None
            if u["role"] == "custodian" and u["email"] in email_to_custodian:
                custodian_id = email_to_custodian[u["email"]].id

            user = User(
                email=u["email"],
                password_hash=hash_password(u["password"]),
                role=UserRole(u["role"]),
                custodian_id=custodian_id,
            )
            db.add(user)
        logger.info("Seeded %d users.", len(users_data))

        # --- Holds ---
        holds_data = _load_json("holds.json")
        for h in holds_data:
            custodian_emails = h.pop("custodian_emails", [])
            status_value = h.pop("status", "active")

            scope_date_start = h.pop("scope_date_start", None)
            scope_date_end = h.pop("scope_date_end", None)

            hold = Hold(
                **h,
                status=HoldStatus(status_value),
                scope_date_start=date.fromisoformat(scope_date_start) if scope_date_start else None,
                scope_date_end=date.fromisoformat(scope_date_end) if scope_date_end else None,
            )

            if status_value == "released":
                hold.released_at = datetime.now(timezone.utc)

            db.add(hold)
            db.flush()

            for email in custodian_emails:
                custodian = email_to_custodian.get(email)
                if custodian:
                    hc = HoldCustodian(hold_id=hold.id, custodian_id=custodian.id)
                    db.add(hc)

        logger.info("Seeded %d holds with custodian assignments.", len(holds_data))

        db.commit()
        logger.info("Database seeding complete.")
    except Exception:
        db.rollback()
        logger.exception("Seeding failed.")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
