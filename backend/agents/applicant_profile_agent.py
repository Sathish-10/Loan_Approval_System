"""
Applicant Profile Agent for comprehensive applicant analysis.

Provides intelligent assessment of loan applicants across multiple dimensions:
- Income stability
- Employment risk
- Credit history
- Application completeness
"""

import sys
from pathlib import Path
from typing import Dict, Any
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils import (
    calculate_debt_to_income,
    get_credit_score_category,
)
from config import (
    EMPLOYMENT_WEIGHTS,
    LOCATION_WEIGHTS,
    AGE_RISK_FACTORS,
    ELIGIBILITY_CRITERIA,
)


class ApplicantProfileAgent:
    """
    Intelligent agent for comprehensive applicant profile analysis.
    Performs multi-dimensional assessment of loan applicants.
    """

    def __init__(self):
        """Initialize the agent"""
        pass

    def analyze_income_stability(
        self,
        age: int,
        monthly_income: float,
        employment_type: str,
        loan_amount: float,
    ) -> Dict[str, Any]:
        """
        Analyze income stability score (0-100).

        Factors:
        - Income level vs minimum threshold
        - Income-to-loan ratio
        - Employment type stability weight
        - Age-based income expectations

        Args:
            age: Applicant age
            monthly_income: Monthly income
            employment_type: Type of employment
            loan_amount: Requested loan amount

        Returns:
            Dict with stability analysis
        """
        # Base score
        base_score = 50.0

        # Minimum income check
        min_income_threshold = ELIGIBILITY_CRITERIA['min_income']
        income_adequacy = min(monthly_income / min_income_threshold, 2.0) * 25
        base_score += income_adequacy

        # Employment stability weight
        emp_weight = EMPLOYMENT_WEIGHTS.get(employment_type, 0.75)
        emp_factor = (emp_weight - 0.6) * 100
        base_score += emp_factor * 0.15

        # Income to loan ratio
        annual_income = monthly_income * 12
        income_to_loan_ratio = (annual_income / loan_amount) * 100 if loan_amount > 0 else 0
        if income_to_loan_ratio > 200:
            loan_ability = 25
        elif income_to_loan_ratio > 100:
            loan_ability = 20
        elif income_to_loan_ratio > 50:
            loan_ability = 15
        else:
            loan_ability = 5
        base_score += loan_ability * 0.15

        # Age factor
        age_factor = (AGE_RISK_FACTORS.get(self._get_age_group(age), 0.8) - 0.6) * 100
        base_score += age_factor * 0.10

        # Normalize to 0-100
        final_score = min(max(base_score, 0), 100)

        # Determine level
        if final_score >= 85:
            level = "Excellent"
            recommendation = "Income is very stable with strong repayment capacity"
        elif final_score >= 70:
            level = "High"
            recommendation = "Income is stable with good repayment capacity"
        elif final_score >= 50:
            level = "Medium"
            recommendation = "Income is adequate but should monitor repayment capacity"
        elif final_score >= 30:
            level = "Low"
            recommendation = "Income may be insufficient; higher risk of default"
        else:
            level = "Very Low"
            recommendation = "Income is very low relative to obligations; high risk"

        return {
            "score": round(final_score, 2),
            "level": level,
            "monthly_income": monthly_income,
            "min_income_threshold": min_income_threshold,
            "employment_type": employment_type,
            "employment_stability_weight": round(emp_weight, 3),
            "factors": {
                "income_adequacy_score": round(income_adequacy, 2),
                "employment_factor": round(emp_factor, 2),
                "loan_ability_score": round(loan_ability, 2),
                "age_factor": round(age_factor, 2),
            },
            "recommendation": recommendation,
        }

    def evaluate_employment_risk(
        self,
        employment_type: str,
        location: str,
        age: int,
        monthly_income: float,
    ) -> Dict[str, Any]:
        """
        Evaluate employment risk (0-100, lower = better).

        Args:
            employment_type: Type of employment
            location: Geographic location
            age: Applicant age
            monthly_income: Monthly income

        Returns:
            Dict with employment risk assessment
        """
        # Employment type risk (inverse of weight)
        emp_weight = EMPLOYMENT_WEIGHTS.get(employment_type, 0.75)
        emp_risk = (1 - emp_weight) * 100

        # Location risk
        loc_weight = LOCATION_WEIGHTS.get(location, 0.95)
        loc_risk = (1 - loc_weight) * 100

        # Age risk (career stability)
        age_factor = AGE_RISK_FACTORS.get(self._get_age_group(age), 0.8)
        age_risk = (1 - age_factor) * 100

        # Income stability as employment indicator
        if monthly_income >= 100000:
            income_stability = 10
        elif monthly_income >= 50000:
            income_stability = 20
        elif monthly_income >= 25000:
            income_stability = 30
        else:
            income_stability = 40

        # Weighted combined risk
        total_risk = (
            emp_risk * 0.40
            + loc_risk * 0.25
            + age_risk * 0.20
            + income_stability * 0.15
        )

        final_risk = min(max(total_risk, 0), 100)

        # Determine risk level
        if final_risk < 20:
            level = "Minimal"
            recommendation = "Employment situation is very stable; low risk"
        elif final_risk < 35:
            level = "Low"
            recommendation = "Employment is stable; acceptable risk profile"
        elif final_risk < 50:
            level = "Medium"
            recommendation = "Employment has some volatility; monitor closely"
        elif final_risk < 70:
            level = "High"
            recommendation = "Employment situation is unstable; higher risk of income loss"
        else:
            level = "Critical"
            recommendation = "Employment is highly unstable; critical risk"

        return {
            "risk_score": round(final_risk, 2),
            "risk_level": level,
            "employment_type": employment_type,
            "employment_stability_weight": round(emp_weight, 3),
            "location": location,
            "location_weight": round(loc_weight, 3),
            "age": age,
            "age_factor": round(age_factor, 3),
            "factors": {
                "employment_risk": round(emp_risk, 2),
                "location_risk": round(loc_risk, 2),
                "age_risk": round(age_risk, 2),
                "income_stability": round(income_stability, 2),
            },
            "recommendation": recommendation,
        }

    def summarize_credit_history(
        self,
        credit_score: int,
        existing_liabilities: float,
        monthly_income: float,
        tenure_months: int,
        loan_amount: float,
        interest_rate: float,
    ) -> Dict[str, Any]:
        """Summarize credit history and creditworthiness."""
        # Credit category
        category = get_credit_score_category(credit_score)

        # Score percentile
        percentile = ((credit_score - 300) / 600) * 100

        # Debt trend indicator
        dti = calculate_debt_to_income(
            monthly_income,
            existing_liabilities,
            loan_amount,
            tenure_months,
            interest_rate,
        )

        # Determine trend
        if existing_liabilities == 0:
            trend = "Insufficient Data"
            trend_text = "No prior debt history available"
        elif dti < 30:
            trend = "Improving"
            trend_text = "Low debt burden suggests improving financial health"
        elif dti < 45:
            trend = "Stable"
            trend_text = "Stable debt profile within acceptable range"
        else:
            trend = "Declining"
            trend_text = "High debt burden suggests financial stress"

        # Interpretation
        if category == "Excellent":
            interpretation = "Excellent credit history; very low default risk"
            recommendation = "Approve with favorable terms"
        elif category == "Good":
            interpretation = "Good credit history; acceptable default risk"
            recommendation = "Approve with standard terms"
        elif category == "Fair":
            interpretation = "Fair credit history; moderate default risk"
            recommendation = "Approve with enhanced monitoring"
        else:  # POOR
            interpretation = "Poor credit history; high default risk"
            recommendation = "Consider additional security or higher interest rate"

        return {
            "credit_score": credit_score,
            "category": category,
            "trend": trend,
            "score_percentile": round(percentile, 1),
            "factors": {
                "trend_text": trend_text,
                "existing_liabilities": existing_liabilities,
                "debt_to_income_ratio": round(dti, 2),
            },
            "interpretation": interpretation,
            "recommendation": recommendation,
        }

    def check_application_completeness(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Check application completeness and data quality."""
        # Required fields
        required_fields = [
            "applicant_id",
            "age",
            "monthly_income",
            "employment_type",
            "credit_score",
            "location",
            "loan_amount",
            "tenure_months",
            "interest_rate",
        ]

        # Check for missing fields
        missing_fields = []
        for field in required_fields:
            if field not in applicant_data or applicant_data[field] is None:
                missing_fields.append(field)

        completed_fields = len(required_fields) - len(missing_fields)

        # Check for inconsistencies
        inconsistency_flags = []
        quality_issues = []
        recommendations = []

        if applicant_data.get("monthly_income", 0) > 0:
            annual_income = applicant_data["monthly_income"] * 12
            if applicant_data.get("loan_amount", 0) > annual_income * 5:
                inconsistency_flags.append(
                    "Loan amount is unusually high relative to annual income"
                )
                recommendations.append("Verify loan amount and income are correct")

        # Credit score range check
        credit_score = applicant_data.get("credit_score", 0)
        if credit_score < 300 or credit_score > 900:
            quality_issues.append(f"Credit score {credit_score} is outside normal range")
            recommendations.append("Verify credit score with bureau")

        # Age reasonableness
        age = applicant_data.get("age", 0)
        if age < 21 or age > 75:
            quality_issues.append(f"Age {age} may indicate data entry error")
            recommendations.append("Verify applicant age")

        # Tenure reasonableness
        tenure = applicant_data.get("tenure_months", 0)
        if tenure < 6 or tenure > 360:
            quality_issues.append(f"Tenure {tenure} months is outside typical range")

        # Calculate completeness score
        completeness_pct = (completed_fields / len(required_fields)) * 100

        # Add data quality factor
        if not quality_issues and not inconsistency_flags:
            completeness_pct = min(completeness_pct + 10, 100)

        return {
            "completeness_score": round(completeness_pct, 1),
            "is_complete": (len(missing_fields) == 0 and len(quality_issues) == 0),
            "total_required_fields": len(required_fields),
            "completed_fields": completed_fields,
            "missing_fields": missing_fields,
            "inconsistency_flags": inconsistency_flags,
            "quality_issues": quality_issues,
            "recommendations": recommendations if recommendations else ["All checks passed"],
        }

    def generate_profile_summary(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate complete applicant profile summary."""
        # Perform all analyses
        income_stability = self.analyze_income_stability(
            age=applicant_data["age"],
            monthly_income=applicant_data["monthly_income"],
            employment_type=applicant_data["employment_type"],
            loan_amount=applicant_data["loan_amount"],
        )

        employment_risk = self.evaluate_employment_risk(
            employment_type=applicant_data["employment_type"],
            location=applicant_data["location"],
            age=applicant_data["age"],
            monthly_income=applicant_data["monthly_income"],
        )

        credit_history = self.summarize_credit_history(
            credit_score=applicant_data["credit_score"],
            existing_liabilities=applicant_data.get("existing_liabilities", 0),
            monthly_income=applicant_data["monthly_income"],
            tenure_months=applicant_data["tenure_months"],
            loan_amount=applicant_data["loan_amount"],
            interest_rate=applicant_data["interest_rate"],
        )

        completeness = self.check_application_completeness(applicant_data)

        # Calculate overall risk score
        income_risk = 100 - income_stability["score"]
        employment_risk_score = employment_risk["risk_score"]
        credit_risk = self._get_credit_risk_score(credit_history["category"])
        completeness_risk = 100 - completeness["completeness_score"]

        overall_risk = (
            income_risk * 0.25
            + employment_risk_score * 0.30
            + credit_risk * 0.30
            + completeness_risk * 0.15
        )

        overall_risk = min(max(overall_risk, 0), 100)

        # Determine overall risk level
        if overall_risk < 20:
            risk_level = "Minimal"
            recommendation = "Very low-risk applicant; recommend approval"
        elif overall_risk < 35:
            risk_level = "Low"
            recommendation = "Low-risk applicant; recommend approval"
        elif overall_risk < 50:
            risk_level = "Medium"
            recommendation = "Medium-risk applicant; approve with monitoring"
        elif overall_risk < 70:
            risk_level = "High"
            recommendation = "High-risk applicant; consider additional security"
        else:
            risk_level = "Critical"
            recommendation = "Critical-risk applicant; recommend rejection or significant risk mitigation"

        return {
            "applicant_id": applicant_data["applicant_id"],
            "income_stability": income_stability,
            "employment_risk": employment_risk,
            "credit_history": credit_history,
            "application_completeness": completeness,
            "overall_risk_score": round(overall_risk, 2),
            "overall_risk_level": risk_level,
            "summary_recommendation": recommendation,
        }

    # Helper methods
    def _get_age_group(self, age: int) -> str:
        """Determine age group"""
        if age < 26:
            return "Young (18-25)"
        elif age <= 45:
            return "Working Age (26-45)"
        elif age <= 60:
            return "Senior (46-60)"
        else:
            return "Retirement (60+)"

    def _get_credit_risk_score(self, category: str) -> float:
        """Convert credit category to risk score"""
        mapping = {
            "Excellent": 10,
            "Good": 25,
            "Fair": 45,
            "Poor": 70,
        }
        return mapping.get(category, 50)
