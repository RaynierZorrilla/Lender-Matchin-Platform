from sqlalchemy import Boolean, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Borrower / Business
    business_name: Mapped[str] = mapped_column(String(255), nullable=False)
    industry: Mapped[str] = mapped_column(String(100), nullable=False)
    state: Mapped[str] = mapped_column(String(2), nullable=False)
    years_in_business: Mapped[float] = mapped_column(Float, nullable=False)
    annual_revenue: Mapped[float] = mapped_column(Float, nullable=False)

    # Personal Guarantor
    fico_score: Mapped[int] = mapped_column(Integer, nullable=False)
    has_bankruptcy: Mapped[bool] = mapped_column(Boolean, default=False)
    has_tax_lien: Mapped[bool] = mapped_column(Boolean, default=False)

    # Business Credit
    paynet_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    trade_lines: Mapped[int] = mapped_column(Integer, default=0)

    # Loan Request
    requested_amount: Mapped[float] = mapped_column(Float, nullable=False)
    term_months: Mapped[int] = mapped_column(Integer, nullable=False)
    equipment_type: Mapped[str] = mapped_column(String(100), nullable=False)
    equipment_year: Mapped[int] = mapped_column(Integer, nullable=False)
    equipment_condition: Mapped[str] = mapped_column(String(50), nullable=False)