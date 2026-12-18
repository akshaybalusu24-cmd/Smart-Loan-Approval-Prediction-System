from __future__ import annotations

from math import pow


def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
    principal = float(principal)
    tenure_months = int(tenure_months)
    monthly_rate = float(annual_rate) / 100 / 12
    if tenure_months <= 0:
        raise ValueError("Tenure must be greater than zero.")
    if principal <= 0:
        raise ValueError("Loan amount must be greater than zero.")
    if monthly_rate == 0:
        return principal / tenure_months
    factor = pow(1 + monthly_rate, tenure_months)
    return principal * monthly_rate * factor / (factor - 1)


def build_comparison(product, monthly_income, existing_emi, credit_score, loan_amount, tenure):
    reasons = []
    score = 50

    rate = product.min_rate
    emi = None
    if rate is not None:
        emi = calculate_emi(loan_amount, rate, tenure)
        reasons.append("Minimum published rate used for estimate")
    else:
        reasons.append("Published rate is awaiting verification")

    affordable = True
    if emi:
        monthly_obligations = existing_emi + emi
        affordability_ratio = monthly_obligations / max(monthly_income, 1)
        if affordability_ratio <= 0.35:
            score += 25
            reasons.append("Estimated EMI fits a conservative affordability range")
        elif affordability_ratio <= 0.50:
            score += 10
            reasons.append("Estimated EMI is within a moderate affordability range")
        else:
            affordable = False
            reasons.append("Estimated EMI may strain the monthly budget")

    eligibility = True
    if product.min_monthly_income and monthly_income < product.min_monthly_income:
        eligibility = False
        reasons.append("Monthly income is below the listed minimum")
    else:
        reasons.append("Monthly income meets the listed minimum or no minimum is published")

    if product.min_credit_score and credit_score:
        if credit_score >= product.min_credit_score:
            score += 15
            reasons.append("Credit score meets the published minimum")
        else:
            eligibility = False
            reasons.append("Credit score is below the published minimum")

    if product.min_amount and loan_amount < product.min_amount:
        eligibility = False
        reasons.append("Requested amount is below the listed loan minimum")
    if product.max_amount and loan_amount > product.max_amount:
        eligibility = False
        reasons.append("Requested amount exceeds the listed loan maximum")
    if product.min_tenure and tenure < product.min_tenure:
        eligibility = False
        reasons.append("Requested tenure is below the listed minimum")
    if product.max_tenure and tenure > product.max_tenure:
        eligibility = False
        reasons.append("Requested tenure exceeds the listed maximum")

    if emi:
        total_repayment = emi * tenure
        total_interest = total_repayment - loan_amount
    else:
        total_repayment = None
        total_interest = None

    return {
        "product": product,
        "eligibility_match": eligibility,
        "affordable": affordable,
        "match_score": max(0, min(100, score)),
        "emi": round(emi, 2) if emi is not None else None,
        "total_interest": round(total_interest, 2) if total_interest is not None else None,
        "total_repayment": round(total_repayment, 2) if total_repayment is not None else None,
        "reasons": reasons,
    }
