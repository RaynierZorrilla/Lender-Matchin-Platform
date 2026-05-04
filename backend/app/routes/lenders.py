from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lender import LenderPolicy
from app.schemas.lender import (
    LenderPolicyCreate,
    LenderPolicyResponse,
    LenderPolicyUpdate,
)

router = APIRouter(prefix="/lenders", tags=["Lender Policies"])


@router.post("", response_model=LenderPolicyResponse)
def create_lender_policy(
    payload: LenderPolicyCreate,
    db: Session = Depends(get_db),
):
    policy = LenderPolicy(**payload.model_dump())

    db.add(policy)
    db.commit()
    db.refresh(policy)

    return policy


@router.get("", response_model=list[LenderPolicyResponse])
def list_lender_policies(db: Session = Depends(get_db)):
    return db.query(LenderPolicy).all()


@router.get("/{policy_id}", response_model=LenderPolicyResponse)
def get_lender_policy(
    policy_id: int,
    db: Session = Depends(get_db),
):
    policy = db.query(LenderPolicy).filter(LenderPolicy.id == policy_id).first()

    if not policy:
        raise HTTPException(status_code=404, detail="Lender policy not found")

    return policy


@router.put("/{policy_id}", response_model=LenderPolicyResponse)
def update_lender_policy(
    policy_id: int,
    payload: LenderPolicyUpdate,
    db: Session = Depends(get_db),
):
    policy = db.query(LenderPolicy).filter(LenderPolicy.id == policy_id).first()

    if not policy:
        raise HTTPException(status_code=404, detail="Lender policy not found")

    for field, value in payload.model_dump().items():
        setattr(policy, field, value)

    db.commit()
    db.refresh(policy)

    return policy