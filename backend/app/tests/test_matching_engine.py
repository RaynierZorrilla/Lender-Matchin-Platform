from app.models.application import LoanApplication
from app.models.lender import LenderPolicy
from app.services.matching_engine import evaluate_policy


def test_policy_is_eligible_when_all_criteria_pass():
    application = LoanApplication(
        business_name="ABC Construction",
        industry="construction",
        state="FL",
        years_in_business=5,
        annual_revenue=500000,
        fico_score=720,
        has_bankruptcy=False,
        has_tax_lien=False,
        paynet_score=700,
        trade_lines=5,
        requested_amount=50000,
        term_months=48,
        equipment_type="construction_equipment",
        equipment_year=2022,
        equipment_condition="used",
    )

    policy = LenderPolicy(
        id=1,
        lender_name="Test Lender",
        program_name="A Tier",
        min_fico=700,
        min_paynet=660,
        min_years_in_business=3,
        min_amount=10000,
        max_amount=100000,
        max_equipment_age=10,
        allowed_states=None,
        excluded_states=["CA"],
        allowed_equipment_types=["construction_equipment"],
        excluded_industries=["cannabis"],
        extra_rules={},
    )

    result = evaluate_policy(application, policy)

    assert result["eligible"] is True
    assert result["fit_score"] == 100
    assert result["reasons"] == ["All evaluated criteria passed"]


def test_policy_rejects_low_fico():
    application = LoanApplication(
        business_name="Low FICO LLC",
        industry="construction",
        state="FL",
        years_in_business=5,
        annual_revenue=500000,
        fico_score=640,
        has_bankruptcy=False,
        has_tax_lien=False,
        paynet_score=700,
        trade_lines=5,
        requested_amount=50000,
        term_months=48,
        equipment_type="construction_equipment",
        equipment_year=2022,
        equipment_condition="used",
    )

    policy = LenderPolicy(
        id=1,
        lender_name="Test Lender",
        program_name="A Tier",
        min_fico=700,
        min_paynet=None,
        min_years_in_business=None,
        min_amount=None,
        max_amount=None,
        max_equipment_age=None,
        allowed_states=None,
        excluded_states=None,
        allowed_equipment_types=None,
        excluded_industries=None,
        extra_rules={},
    )

    result = evaluate_policy(application, policy)

    assert result["eligible"] is False
    assert "Minimum FICO required is 700" in result["reasons"][0]


def test_policy_rejects_excluded_state():
    application = LoanApplication(
        business_name="California Biz",
        industry="construction",
        state="CA",
        years_in_business=5,
        annual_revenue=500000,
        fico_score=720,
        has_bankruptcy=False,
        has_tax_lien=False,
        paynet_score=700,
        trade_lines=5,
        requested_amount=50000,
        term_months=48,
        equipment_type="construction_equipment",
        equipment_year=2022,
        equipment_condition="used",
    )

    policy = LenderPolicy(
        id=1,
        lender_name="Test Lender",
        program_name="No CA Program",
        min_fico=None,
        min_paynet=None,
        min_years_in_business=None,
        min_amount=None,
        max_amount=None,
        max_equipment_age=None,
        allowed_states=None,
        excluded_states=["CA"],
        allowed_equipment_types=None,
        excluded_industries=None,
        extra_rules={},
    )

    result = evaluate_policy(application, policy)

    assert result["eligible"] is False
    assert "Applicant state CA is excluded" in result["reasons"]


def test_policy_rejects_disallowed_equipment_type():
    application = LoanApplication(
        business_name="Restaurant Biz",
        industry="restaurant",
        state="FL",
        years_in_business=5,
        annual_revenue=500000,
        fico_score=720,
        has_bankruptcy=False,
        has_tax_lien=False,
        paynet_score=700,
        trade_lines=5,
        requested_amount=50000,
        term_months=48,
        equipment_type="restaurant_equipment",
        equipment_year=2022,
        equipment_condition="used",
    )

    policy = LenderPolicy(
        id=1,
        lender_name="Test Lender",
        program_name="Construction Only",
        min_fico=None,
        min_paynet=None,
        min_years_in_business=None,
        min_amount=None,
        max_amount=None,
        max_equipment_age=None,
        allowed_states=None,
        excluded_states=None,
        allowed_equipment_types=["construction_equipment"],
        excluded_industries=None,
        extra_rules={},
    )

    result = evaluate_policy(application, policy)

    assert result["eligible"] is False
    assert "Equipment type restaurant_equipment is not allowed" in result["reasons"]