from sqlalchemy import Float, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class LenderPolicy(Base):
    __tablename__ = "lender_policies"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    lender_name: Mapped[str] = mapped_column(String(255), nullable=False)
    program_name: Mapped[str] = mapped_column(String(255), nullable=False)

    min_fico: Mapped[int | None] = mapped_column(Integer, nullable=True)
    min_paynet: Mapped[int | None] = mapped_column(Integer, nullable=True)
    min_years_in_business: Mapped[float | None] = mapped_column(Float, nullable=True)

    min_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_amount: Mapped[float | None] = mapped_column(Float, nullable=True)

    max_equipment_age: Mapped[int | None] = mapped_column(Integer, nullable=True)

    allowed_states: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    excluded_states: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)

    allowed_equipment_types: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)
    excluded_industries: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)

    extra_rules: Mapped[dict | None] = mapped_column(JSONB, nullable=True)