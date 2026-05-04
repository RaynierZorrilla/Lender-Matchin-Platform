from sqlalchemy import Boolean, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class MatchResult(Base):
    __tablename__ = "match_results"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    application_id: Mapped[int] = mapped_column(
        ForeignKey("loan_applications.id"),
        nullable=False,
    )

    lender_policy_id: Mapped[int] = mapped_column(
        ForeignKey("lender_policies.id"),
        nullable=False,
    )

    lender_name: Mapped[str] = mapped_column(String(255), nullable=False)
    program_name: Mapped[str] = mapped_column(String(255), nullable=False)

    eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    fit_score: Mapped[float] = mapped_column(Float, nullable=False)

    reasons: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    criteria_results: Mapped[list[dict]] = mapped_column(JSONB, nullable=False)