from typing import Any

from pydantic import BaseModel, Field


class LenderPolicyBase(BaseModel):
    lender_name: str = Field(..., min_length=1)
    program_name: str = Field(..., min_length=1)

    min_fico: int | None = None
    min_paynet: int | None = None
    min_years_in_business: float | None = None

    min_amount: float | None = None
    max_amount: float | None = None

    max_equipment_age: int | None = None

    allowed_states: list[str] | None = None
    excluded_states: list[str] | None = None

    allowed_equipment_types: list[str] | None = None
    excluded_industries: list[str] | None = None

    extra_rules: dict[str, Any] | None = None


class LenderPolicyCreate(LenderPolicyBase):
    pass


class LenderPolicyUpdate(LenderPolicyBase):
    pass


class LenderPolicyResponse(LenderPolicyBase):
    id: int

    class Config:
        from_attributes = True