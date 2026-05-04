from pydantic import BaseModel, Field


class ApplicationCreate(BaseModel):
    business_name: str = Field(..., min_length=1)
    industry: str
    state: str = Field(..., min_length=2, max_length=2)
    years_in_business: float = Field(..., ge=0)
    annual_revenue: float = Field(..., ge=0)

    fico_score: int = Field(..., ge=300, le=850)
    has_bankruptcy: bool = False
    has_tax_lien: bool = False

    paynet_score: int | None = None
    trade_lines: int = Field(default=0, ge=0)

    requested_amount: float = Field(..., gt=0)
    term_months: int = Field(..., gt=0)
    equipment_type: str
    equipment_year: int
    equipment_condition: str


class ApplicationResponse(ApplicationCreate):
    id: int

    class Config:
        from_attributes = True