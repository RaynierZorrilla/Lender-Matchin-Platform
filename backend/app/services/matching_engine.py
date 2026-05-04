from datetime import datetime

from app.models.application import LoanApplication
from app.models.lender import LenderPolicy


def add_criterion(
    results: list[dict],
    reasons: list[str],
    criterion: str,
    passed: bool,
    required,
    actual,
    reason: str,
):
    results.append(
        {
            "criterion": criterion,
            "passed": passed,
            "required": required,
            "actual": actual,
            "reason": reason,
        }
    )

    if not passed:
        reasons.append(reason)


def calculate_equipment_age(equipment_year: int) -> int:
    current_year = datetime.now().year
    return current_year - equipment_year


def evaluate_policy(
    application: LoanApplication,
    policy: LenderPolicy,
) -> dict:
    criteria_results = []
    rejection_reasons = []

    # FICO
    if policy.min_fico is not None:
        passed = application.fico_score >= policy.min_fico
        add_criterion(
            criteria_results,
            rejection_reasons,
            "fico_score",
            passed,
            f">= {policy.min_fico}",
            application.fico_score,
            (
                "FICO requirement met"
                if passed
                else f"Minimum FICO required is {policy.min_fico}, but applicant has {application.fico_score}"
            ),
        )

    # PayNet
    if policy.min_paynet is not None:
        if application.paynet_score is None:
            passed = False
            reason = f"Minimum PayNet required is {policy.min_paynet}, but applicant has no PayNet score"
        else:
            passed = application.paynet_score >= policy.min_paynet
            reason = (
                "PayNet requirement met"
                if passed
                else f"Minimum PayNet required is {policy.min_paynet}, but applicant has {application.paynet_score}"
            )

        add_criterion(
            criteria_results,
            rejection_reasons,
            "paynet_score",
            passed,
            f">= {policy.min_paynet}",
            application.paynet_score,
            reason,
        )

    # Years in business
    if policy.min_years_in_business is not None:
        passed = application.years_in_business >= policy.min_years_in_business
        add_criterion(
            criteria_results,
            rejection_reasons,
            "years_in_business",
            passed,
            f">= {policy.min_years_in_business}",
            application.years_in_business,
            (
                "Time in business requirement met"
                if passed
                else f"Minimum years in business required is {policy.min_years_in_business}, but applicant has {application.years_in_business}"
            ),
        )

    # Amount min
    if policy.min_amount is not None:
        passed = application.requested_amount >= policy.min_amount
        add_criterion(
            criteria_results,
            rejection_reasons,
            "min_amount",
            passed,
            f">= {policy.min_amount}",
            application.requested_amount,
            (
                "Minimum amount requirement met"
                if passed
                else f"Minimum requested amount is {policy.min_amount}, but applicant requested {application.requested_amount}"
            ),
        )

    # Amount max
    if policy.max_amount is not None:
        passed = application.requested_amount <= policy.max_amount
        add_criterion(
            criteria_results,
            rejection_reasons,
            "max_amount",
            passed,
            f"<= {policy.max_amount}",
            application.requested_amount,
            (
                "Maximum amount requirement met"
                if passed
                else f"Maximum requested amount is {policy.max_amount}, but applicant requested {application.requested_amount}"
            ),
        )

    # Excluded states
    if policy.excluded_states:
        state = application.state.upper()
        excluded_states = [s.upper() for s in policy.excluded_states]
        passed = state not in excluded_states
        add_criterion(
            criteria_results,
            rejection_reasons,
            "excluded_states",
            passed,
            f"not in {excluded_states}",
            state,
            (
                "State restriction met"
                if passed
                else f"Applicant state {state} is excluded"
            ),
        )

    # Allowed states
    if policy.allowed_states:
        state = application.state.upper()
        allowed_states = [s.upper() for s in policy.allowed_states]
        passed = state in allowed_states
        add_criterion(
            criteria_results,
            rejection_reasons,
            "allowed_states",
            passed,
            f"in {allowed_states}",
            state,
            (
                "State requirement met"
                if passed
                else f"Applicant state {state} is not allowed"
            ),
        )

    # Excluded industries
    if policy.excluded_industries:
        industry = application.industry.lower()
        excluded = [i.lower() for i in policy.excluded_industries]
        passed = industry not in excluded
        add_criterion(
            criteria_results,
            rejection_reasons,
            "excluded_industries",
            passed,
            f"not in {excluded}",
            industry,
            (
                "Industry restriction met"
                if passed
                else f"Applicant industry {industry} is excluded"
            ),
        )

    # Equipment type
    if policy.allowed_equipment_types:
        equipment_type = application.equipment_type.lower()
        allowed_equipment = [e.lower() for e in policy.allowed_equipment_types]
        passed = equipment_type in allowed_equipment
        add_criterion(
            criteria_results,
            rejection_reasons,
            "allowed_equipment_types",
            passed,
            f"in {allowed_equipment}",
            equipment_type,
            (
                "Equipment type requirement met"
                if passed
                else f"Equipment type {equipment_type} is not allowed"
            ),
        )

    # Equipment age
    if policy.max_equipment_age is not None:
        equipment_age = calculate_equipment_age(application.equipment_year)
        passed = equipment_age <= policy.max_equipment_age
        add_criterion(
            criteria_results,
            rejection_reasons,
            "max_equipment_age",
            passed,
            f"<= {policy.max_equipment_age}",
            equipment_age,
            (
                "Equipment age requirement met"
                if passed
                else f"Maximum equipment age is {policy.max_equipment_age}, but equipment age is {equipment_age}"
            ),
        )

    total_checks = len(criteria_results)
    passed_checks = sum(1 for item in criteria_results if item["passed"])

    fit_score = 0 if total_checks == 0 else round((passed_checks / total_checks) * 100, 2)
    eligible = len(rejection_reasons) == 0

    return {
        "lender_policy_id": policy.id,
        "lender_name": policy.lender_name,
        "program_name": policy.program_name,
        "eligible": eligible,
        "fit_score": fit_score,
        "reasons": rejection_reasons if rejection_reasons else ["All evaluated criteria passed"],
        "criteria_results": criteria_results,
    }