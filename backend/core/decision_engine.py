"""
Fast Decision Engine - Rule-Based Loan Approval
Provides quick lending decisions based on financial rules and risk assessment.
Typical response time: < 5 seconds
"""

from typing import Dict, Any, Tuple
from dataclasses import dataclass


@dataclass
class RiskFactors:
    """Aggregated risk factors for loan decision"""
    credit_score_risk: float
    age_risk: float
    dti_risk: float
    lti_risk: float
    employment_risk: float
    combined_risk_score: float


@dataclass
class DecisionResult:
    """Result of loan approval decision"""
    decision: str
    risk_score: float
    risk_level: str
    confidence_level: float
    confidence_percentage: float
    is_eligible: bool
    key_decision_factors: list
    explanation: str
    approval_conditions: list
    recommended_loan_amount: dict
    recommended_interest_rate: dict


class LoanDecisionEngine:
    """Rule-based engine for fast loan approval decisions"""

    # Risk weights (sum = 1.0)
    RISK_WEIGHTS = {
        'age': 0.15,
        'credit_score': 0.25,
        'dti_ratio': 0.30,
        'lti_ratio': 0.20,
        'employment': 0.10,
    }

    # Risk thresholds
    RISK_THRESHOLDS = {
        'approved': 25,
        'conditional': 40,
        'review': 55,
        'review_high': 70,
    }

    # Eligibility criteria (minimum requirements)
    ELIGIBILITY_CRITERIA = {
        'min_credit_score': 600,
        'max_dti_ratio': 0.60,
        'max_lti_ratio': 6.0,
        'min_age': 18,
        'max_age': 70,
    }

    @staticmethod
    def calculate_credit_score_risk(credit_score: int) -> Tuple[float, str]:
        """Calculate credit score risk and category"""
        if credit_score >= 750:
            return 0.1, "Excellent"
        elif credit_score >= 700:
            return 0.25, "Good"
        elif credit_score >= 650:
            return 0.45, "Fair"
        else:
            return 0.7, "Poor"

    @staticmethod
    def calculate_age_risk(age: int) -> float:
        """Calculate age-based risk"""
        if 25 <= age <= 45:
            return 0.1
        elif 18 <= age < 25:
            return 0.3
        elif 45 < age <= 60:
            return 0.2
        else:
            return 0.5

    @staticmethod
    def calculate_dti_risk(dti_ratio: float) -> float:
        """Calculate debt-to-income ratio risk"""
        if dti_ratio <= 0.30:
            return 0.1
        elif dti_ratio <= 0.43:
            return 0.25
        elif dti_ratio <= 0.55:
            return 0.45
        else:
            return 0.7

    @staticmethod
    def calculate_lti_risk(lti_ratio: float) -> float:
        """Calculate loan-to-income ratio risk"""
        if lti_ratio <= 3.0:
            return 0.1
        elif lti_ratio <= 4.0:
            return 0.25
        elif lti_ratio <= 5.0:
            return 0.45
        else:
            return 0.7

    @staticmethod
    def calculate_employment_risk(employment_type: str) -> float:
        """Calculate employment stability risk"""
        employment_risks = {
            "Salaried": 0.1,
            "Self-Employed": 0.4,
            "Freelancer": 0.5,
            "Retired": 0.3,
        }
        return employment_risks.get(employment_type, 0.5)

    def calculate_risk_factors(self, applicant_data: Dict[str, Any]) -> RiskFactors:
        """Calculate all risk factors for applicant"""
        age = applicant_data.get("age", 0)
        credit_score = applicant_data.get("credit_score", 0)
        dti_ratio = applicant_data.get("dti_ratio", 0)
        lti_ratio = applicant_data.get("lti_ratio", 0)
        employment_type = applicant_data.get("employment_type", "Other")

        credit_risk, _ = self.calculate_credit_score_risk(credit_score)
        age_risk = self.calculate_age_risk(age)
        dti_risk = self.calculate_dti_risk(dti_ratio)
        lti_risk = self.calculate_lti_risk(lti_ratio)
        employment_risk = self.calculate_employment_risk(employment_type)

        combined_score = (
            age_risk * self.RISK_WEIGHTS['age'] +
            credit_risk * self.RISK_WEIGHTS['credit_score'] +
            dti_risk * self.RISK_WEIGHTS['dti_ratio'] +
            lti_risk * self.RISK_WEIGHTS['lti_ratio'] +
            employment_risk * self.RISK_WEIGHTS['employment']
        ) * 100

        return RiskFactors(
            credit_score_risk=credit_risk,
            age_risk=age_risk,
            dti_risk=dti_risk,
            lti_risk=lti_risk,
            employment_risk=employment_risk,
            combined_risk_score=combined_score,
        )

    def check_eligibility(self, applicant_data: Dict[str, Any]) -> bool:
        """Check if applicant meets minimum eligibility criteria"""
        age = applicant_data.get("age", 0)
        credit_score = applicant_data.get("credit_score", 0)
        monthly_income = applicant_data.get("monthly_income", 0)
        dti_ratio = applicant_data.get("dti_ratio", 0)
        lti_ratio = applicant_data.get("lti_ratio", 0)

        return (
            credit_score >= self.ELIGIBILITY_CRITERIA['min_credit_score'] and
            dti_ratio <= self.ELIGIBILITY_CRITERIA['max_dti_ratio'] and
            lti_ratio <= self.ELIGIBILITY_CRITERIA['max_lti_ratio'] and
            age >= self.ELIGIBILITY_CRITERIA['min_age'] and
            age <= self.ELIGIBILITY_CRITERIA['max_age'] and
            monthly_income > 0
        )

    def determine_decision(self, risk_score: float, is_eligible: bool) -> Tuple[str, float, str]:
        """Determine approval decision based on risk score and eligibility"""
        if not is_eligible:
            return "Rejected", 0.95, "Applicant does not meet minimum eligibility criteria."

        if risk_score < self.RISK_THRESHOLDS['approved']:
            return "Approved", 0.92, (
                "Applicant has excellent financial profile with strong income, "
                "good credit score, and manageable debt levels. "
                "Recommend approval with standard terms."
            )
        elif risk_score < self.RISK_THRESHOLDS['conditional']:
            return "Approved", 0.85, (
                "Applicant demonstrates solid financial position with acceptable risk profile. "
                "Recommend approval with standard terms."
            )
        elif risk_score < self.RISK_THRESHOLDS['review']:
            return "Conditional Approval", 0.78, (
                "Applicant shows moderate risk. Recommend approval with conditions: "
                "may require co-borrower, higher down payment, or additional documentation."
            )
        elif risk_score < self.RISK_THRESHOLDS['review_high']:
            return "Review Required", 0.65, (
                "Applicant's financial profile requires additional review by credit officer. "
                "Further analysis of income sources and liabilities needed."
            )
        else:
            return "Rejected", 0.88, (
                "Applicant presents significant financial risk. "
                "Recommend rejection or request substantial improvement in financial position."
            )

    def make_decision(self, applicant_data: Dict[str, Any]) -> DecisionResult:
        """Make a loan approval decision for applicant"""
        risk_factors = self.calculate_risk_factors(applicant_data)
        is_eligible = self.check_eligibility(applicant_data)
        decision, confidence, recommendation = self.determine_decision(
            risk_factors.combined_risk_score, is_eligible
        )

        credit_score = applicant_data.get("credit_score", 0)
        _, credit_category = self.calculate_credit_score_risk(credit_score)
        age = applicant_data.get("age", 0)
        employment_type = applicant_data.get("employment_type", "Unknown")
        dti_ratio = applicant_data.get("dti_ratio", 0)
        lti_ratio = applicant_data.get("lti_ratio", 0)
        loan_amount = applicant_data.get("loan_amount", 0)
        monthly_income = applicant_data.get("monthly_income", 1)
        interest_rate = applicant_data.get("interest_rate", 0)

        risk_level = (
            "Low" if risk_factors.combined_risk_score < 30
            else "Medium" if risk_factors.combined_risk_score < 50
            else "High"
        )

        approval_condition = {
            "Approved": "Standard loan terms apply",
            "Conditional Approval": "Requires co-borrower or additional collateral",
            "Review Required": "Requires detailed income verification",
            "Rejected": "Not eligible at this time",
        }.get(decision, "Requires detailed review")

        return DecisionResult(
            decision=decision,
            risk_score=round(risk_factors.combined_risk_score, 2),
            risk_level=risk_level,
            confidence_level=confidence,
            confidence_percentage=round(confidence * 100, 1),
            is_eligible=is_eligible,
            key_decision_factors=[
                f"Credit Score: {credit_score} ({credit_category})",
                f"Debt-to-Income Ratio: {(dti_ratio * 100):.1f}%",
                f"Loan-to-Income Ratio: {lti_ratio:.2f}x",
                f"Age: {age} years",
                f"Employment: {employment_type}",
            ],
            explanation=recommendation,
            approval_conditions=[approval_condition],
            recommended_loan_amount={
                "max_safe_amount": round(min(loan_amount, monthly_income * 4.5), 2),
                "recommended_amount": round(
                    loan_amount * (1 - risk_factors.combined_risk_score / 200), 2
                ),
            },
            recommended_interest_rate={
                "base_rate": interest_rate,
                "adjusted_rate": round(interest_rate + (risk_factors.combined_risk_score / 100), 2),
            },
        )


# Legacy function for backward compatibility
def make_fast_decision(applicant_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Legacy function for backward compatibility.
    Use LoanDecisionEngine.make_decision() instead.
    """
    engine = LoanDecisionEngine()
    result = engine.make_decision(applicant_data)

    return {
        "decision": result.decision,
        "risk_score": result.risk_score,
        "risk_level": result.risk_level,
        "confidence_level": result.confidence_level,
        "confidence_percentage": result.confidence_percentage,
        "is_eligible": result.is_eligible,
        "key_decision_factors": result.key_decision_factors,
        "explanation": result.explanation,
        "approval_conditions": result.approval_conditions,
        "recommended_loan_amount": result.recommended_loan_amount,
        "recommended_interest_rate": result.recommended_interest_rate,
    }
