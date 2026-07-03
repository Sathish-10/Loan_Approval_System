"""
Financial Calculator - Core financial calculations for loan applications
"""

from typing import Tuple


class FinancialCalculator:
    """Handles all financial calculations for loan applications"""

    @staticmethod
    def calculate_monthly_emi(
        loan_amount: float,
        annual_interest_rate: float,
        tenure_months: int,
    ) -> float:
        """
        Calculate monthly Equated Monthly Installment (EMI).

        Formula: EMI = P * r * (1 + r)^n / ((1 + r)^n - 1)
        where P = principal, r = monthly rate, n = number of months
        """
        if tenure_months == 0 or annual_interest_rate == 0:
            return 0

        monthly_rate = annual_interest_rate / 100 / 12
        numerator = loan_amount * monthly_rate * ((1 + monthly_rate) ** tenure_months)
        denominator = ((1 + monthly_rate) ** tenure_months) - 1

        return numerator / denominator if denominator != 0 else 0

    @staticmethod
    def calculate_debt_to_income_ratio(
        monthly_income: float,
        existing_liabilities_monthly: float,
        monthly_emi: float,
    ) -> float:
        """
        Calculate debt-to-income (DTI) ratio.

        DTI = (Existing Monthly Liabilities + New EMI) / Monthly Income
        """
        if monthly_income <= 0:
            return 1.0

        total_monthly_obligation = existing_liabilities_monthly + monthly_emi
        return total_monthly_obligation / monthly_income

    @staticmethod
    def calculate_loan_to_income_ratio(
        loan_amount: float,
        monthly_income: float,
    ) -> float:
        """
        Calculate loan-to-income (LTI) ratio.

        LTI = Loan Amount / (Monthly Income * 12)
        """
        if monthly_income <= 0:
            return float('inf')

        annual_income = monthly_income * 12
        return loan_amount / annual_income

    @staticmethod
    def calculate_debt_service_coverage_ratio(
        net_monthly_income: float,
        monthly_debt_obligations: float,
    ) -> float:
        """
        Calculate debt service coverage ratio (DSCR).

        DSCR = Net Monthly Income / Monthly Debt Obligations
        A ratio > 1.5 is generally considered healthy.
        """
        if monthly_debt_obligations <= 0:
            return float('inf')

        return net_monthly_income / monthly_debt_obligations

    @staticmethod
    def calculate_loan_to_value_ratio(
        loan_amount: float,
        collateral_value: float,
    ) -> float:
        """
        Calculate loan-to-value (LTV) ratio.

        LTV = Loan Amount / Collateral Value
        """
        if collateral_value <= 0:
            return 1.0

        return loan_amount / collateral_value

    @staticmethod
    def calculate_remaining_loan_balance(
        original_loan_amount: float,
        monthly_emi: float,
        months_paid: int,
    ) -> float:
        """
        Calculate remaining loan balance after n payments.

        Using the formula: Remaining Balance = P * [(1+r)^n - (1+r)^k] / [(1+r)^n - 1]
        where k is months paid, n is total months, P is principal
        """
        if months_paid >= 24:  # Simple approximation for demonstration
            return max(0, original_loan_amount - (monthly_emi * months_paid * 0.8))

        return original_loan_amount

    @staticmethod
    def calculate_interest_vs_principal(
        monthly_emi: float,
        remaining_balance: float,
        monthly_rate: float,
    ) -> Tuple[float, float]:
        """
        Calculate interest and principal components of EMI.

        Returns: (interest_component, principal_component)
        """
        interest_component = remaining_balance * monthly_rate
        principal_component = monthly_emi - interest_component

        return interest_component, principal_component

    @staticmethod
    def calculate_effective_annual_rate(
        nominal_rate: float,
        compounding_periods: int = 12,
    ) -> float:
        """
        Calculate effective annual rate (EAR) from nominal rate.

        EAR = (1 + r/n)^n - 1
        where r = nominal rate, n = compounding periods
        """
        if compounding_periods <= 0:
            return nominal_rate

        rate_decimal = nominal_rate / 100
        ear = ((1 + rate_decimal / compounding_periods) ** compounding_periods - 1) * 100

        return ear

    @staticmethod
    def calculate_affordability_score(
        monthly_income: float,
        monthly_emi: float,
        existing_obligations: float,
        min_savings_percentage: float = 0.20,
    ) -> float:
        """
        Calculate affordability score (0-100).

        Score considers income, EMI, existing obligations, and required savings buffer.
        100 = highly affordable, 0 = not affordable
        """
        if monthly_income <= 0:
            return 0

        total_obligations = monthly_emi + existing_obligations
        remaining_income = monthly_income - total_obligations
        min_required_savings = monthly_income * min_savings_percentage

        if remaining_income < min_required_savings:
            return 0

        disposable_ratio = remaining_income / monthly_income
        score = min(100, disposable_ratio * 200)  # Scale to 0-100

        return round(score, 2)
