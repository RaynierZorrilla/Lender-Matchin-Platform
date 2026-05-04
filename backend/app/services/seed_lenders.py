import json
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.lender import LenderPolicy


BASE_DIR = Path(__file__).resolve().parent.parent.parent

POLICIES_PATH = BASE_DIR / "data" / "normalized_policies.json"


def seed_lenders(db: Session):

    existing = db.query(LenderPolicy).first()

    if existing:
        return

    with open(POLICIES_PATH, "r") as file:
        policies = json.load(file)

    for policy in policies:
        db.add(LenderPolicy(**policy))

    db.commit()