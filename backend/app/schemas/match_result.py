from typing import Any

from pydantic import BaseModel


class CriterionResult(BaseModel):
    criterion: str
    passed: bool
    required: Any
    actual: Any
    reason: str


class MatchResultResponse(BaseModel):
    id: int
    application_id: int
    lender_policy_id: int
    lender_name: str
    program_name: str
    eligible: bool
    fit_score: float
    reasons: list[str]
    criteria_results: list[dict]

    class Config:
        from_attributes = True