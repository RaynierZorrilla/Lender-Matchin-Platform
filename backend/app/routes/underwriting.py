from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.application import LoanApplication
from app.models.lender import LenderPolicy
from app.models.match_result import MatchResult
from app.schemas.match_result import MatchResultResponse
from app.services.matching_engine import evaluate_policy

router = APIRouter(prefix="/underwriting", tags=["Underwriting"])


@router.post("/run/{application_id}", response_model=list[MatchResultResponse])
def run_underwriting(
    application_id: int,
    db: Session = Depends(get_db),
):
    application = (
        db.query(LoanApplication)
        .filter(LoanApplication.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    policies = db.query(LenderPolicy).all()

    if not policies:
        raise HTTPException(status_code=400, detail="No lender policies found")

    db.query(MatchResult).filter(
        MatchResult.application_id == application_id
    ).delete()

    results = []

    for policy in policies:
        evaluation = evaluate_policy(application, policy)

        match_result = MatchResult(
            application_id=application.id,
            lender_policy_id=evaluation["lender_policy_id"],
            lender_name=evaluation["lender_name"],
            program_name=evaluation["program_name"],
            eligible=evaluation["eligible"],
            fit_score=evaluation["fit_score"],
            reasons=evaluation["reasons"],
            criteria_results=evaluation["criteria_results"],
        )

        db.add(match_result)
        results.append(match_result)

    db.commit()

    for result in results:
        db.refresh(result)

    results.sort(key=lambda item: item.fit_score, reverse=True)

    return results


@router.get(
    "/applications/{application_id}/results",
    response_model=list[MatchResultResponse],
)
def get_application_results(
    application_id: int,
    db: Session = Depends(get_db),
):
    return (
        db.query(MatchResult)
        .filter(MatchResult.application_id == application_id)
        .order_by(MatchResult.fit_score.desc())
        .all()
    )