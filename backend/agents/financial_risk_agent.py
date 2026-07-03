"""
Financial Risk Analysis Agent for comprehensive risk assessment.

Provides deep financial risk analysis across multiple dimensions:
- Debt-to-Income ratio analysis with risk classification
- Credit score risk level assessment
- Loan amount risk evaluation
- Anomaly detection in applicant profiles
- Comprehensive reasoning and recommendations
"""

import sys
from pathlib import Path
from typing import Dict, Any
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils import (
    calculate_emi,
    calculate_debt_to_income,
    calculate_loan_to_income,
    get_credit_score_category,
)
from config import (
    EMPLOYMENT_WEIGHTS,
    LOCATION_WEIGHTS,
    AGE_RISK_FACTORS,
    ELIGIBILITY_CRITERIA,
)


class FinancialRiskAnalysisAgent:
    """
    Intelligent agent for comprehensive financial risk analysis.
    Evaluates debt burden, credit risk, loan amount risk, and detects anomalies.
    """

    def __init__(self):
        """Initialize the agent"""
        pass

    def analyze_debt_to_income(
        self,
        monthly_income: float,
        existing_liabilities: float,
        loan_amount: float,
        tenure_months: int,
        interest_rate: float,
    ) -> Dict[str, Any]:
        """
        Analyze Debt-to-Income (DTI) ratio with risk assessment.

        DTI = (Monthly Obligations) / (Gross Monthly Income)

        Args:
            monthly_income: Monthly gross income
            existing_liabilities: Total outstanding loans in ₹
            loan_amount: Requested loan amount in ₹
            tenure_months: Loan tenure in months
            interest_rate: Interest rate in %

        Returns:
            Dict with DTI analysis, risk level, and recommendations
        """
        # Calculate DTI ratio
        dti_ratio = calculate_debt_to_income(
            monthly_income,
            existing_liabilities,
            loan_amount,
            tenure_months,
            interest_rate,
        )

        # DTI as percentage
        dti_percentage = dti_ratio * 100

        # Calculate EMI for new loan
        emi = calculate_emi(loan_amount, interest_rate, tenure_months)

        # Existing monthly obligations
        existing_monthly_obligation = 0
        if existing_liabilities > 0:
            # Assume 5-year average tenure for existing liabilities
            existing_monthly_obligation = calculate_emi(existing_liabilities, 8.5, 60)

        # Risk classification based on DTI
        max_dti_threshold = ELIGIBILITY_CRITERIA["max_debt_to_income"]

        if dti_percentage < 20:
            risk_level = "Minimal"
            risk_score = 5
            recommendation = "Excellent DTI ratio; very low debt burden risk"
        elif dti_percentage < 35:
            risk_level = "Low"
            risk_score = 15
            recommendation = "Good DTI ratio; acceptable debt burden"
        elif dti_percentage < 45:
            risk_level = "Medium"
            risk_score = 35
            recommendation = "Moderate DTI ratio; manageable but monitor closely"
        elif dti_percentage <= max_dti_threshold * 100:
            risk_level = "High"
            risk_score = 55
            recommendation = "High DTI ratio; applicant near maximum debt capacity"
        else:
            risk_level = "Critical"
            risk_score = 80
            recommendation = "DTI exceeds safe limits; high risk of payment default"

        # Calculate debt sustainability ratio
        disposable_income = monthly_income - (existing_monthly_obligation + emi)
        debt_sustainability = disposable_income / monthly_income if monthly_income > 0 else 0

        return {
            "dti_ratio": round(dti_ratio, 4),
            "dti_percentage": round(dti_percentage, 2),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "max_dti_threshold": max_dti_threshold,
            "is_within_threshold": dti_percentage <= max_dti_threshold * 100,
            "factors": {
                "monthly_income": monthly_income,
                "existing_liabilities": existing_liabilities,
                "existing_monthly_obligation": round(existing_monthly_obligation, 2),
                "new_loan_emi": round(emi, 2),
                "total_monthly_obligations": round(
                    existing_monthly_obligation + emi, 2
                ),
                "disposable_income": round(disposable_income, 2),
                "debt_sustainability_ratio": round(debt_sustainability, 4),
            },
            "recommendation": recommendation,
        }

    def assess_credit_score_risk(
        self,
        credit_score: int,
        existing_liabilities: float,
        monthly_income: float,
        tenure_months: int,
        loan_amount: float,
        interest_rate: float,
    ) -> Dict[str, Any]:
        """
        Assess credit score risk level with historical context.

        Args:
            credit_score: CIBIL credit score (300-900)
            existing_liabilities: Outstanding loans in ₹
            monthly_income: Monthly income
            tenure_months: Loan tenure
            loan_amount: Loan amount
            interest_rate: Interest rate

        Returns:
            Dict with credit risk assessment
        """
        # Credit score category
        category = get_credit_score_category(credit_score)

        # Risk score mapping (0-100, higher = worse)
        if credit_score >= 750:
            risk_score = 5
            risk_level = "Minimal"
            risk_interpretation = "Excellent credit history; very trustworthy"
        elif credit_score >= 700:
            risk_score = 15
            risk_level = "Low"
            risk_interpretation = "Good credit history; reliable payment record"
        elif credit_score >= 650:
            risk_score = 30
            risk_level = "Medium"
            risk_interpretation = "Fair credit history; acceptable but monitor"
        elif credit_score >= 600:
            risk_score = 50
            risk_level = "High"
            risk_interpretation = "Poor credit history; elevated default risk"
        else:
            risk_score = 75
            risk_level = "Critical"
            risk_interpretation = "Very poor credit history; significant default risk"

        # Score percentile (within 300-900 range)
        percentile = ((credit_score - 300) / 600) * 100

        # Calculate debt burden relative to income
        dti = calculate_debt_to_income(
            monthly_income, existing_liabilities, loan_amount, tenure_months, interest_rate
        )

        # Credit trend inference from DTI and liabilities
        if existing_liabilities == 0:
            trend = "Insufficient Data"
            trend_interpretation = "No prior debt history available"
        elif dti < 0.30:
            trend = "Improving"
            trend_interpretation = "Low debt burden suggests improving financial health"
        elif dti < 0.45:
            trend = "Stable"
            trend_interpretation = "Stable debt profile; consistent payment capability"
        else:
            trend = "Declining"
            trend_interpretation = "High debt burden suggests financial stress"

        # Historical default probability (based on credit score)
        if credit_score >= 750:
            default_probability = 0.01  # 1%
        elif credit_score >= 700:
            default_probability = 0.03  # 3%
        elif credit_score >= 650:
            default_probability = 0.08  # 8%
        elif credit_score >= 600:
            default_probability = 0.15  # 15%
        else:
            default_probability = 0.30  # 30%

        return {
            "credit_score": credit_score,
            "credit_score_category": category,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "score_percentile": round(percentile, 1),
            "risk_interpretation": risk_interpretation,
            "factors": {
                "credit_trend": trend,
                "trend_interpretation": trend_interpretation,
                "existing_liabilities": existing_liabilities,
                "dti_ratio": round(dti * 100, 2),
                "historical_default_probability": round(default_probability * 100, 2),
            },
            "recommendation": self._get_credit_recommendation(risk_level),
        }

    def evaluate_loan_amount_risk(
        self,
        loan_amount: float,
        monthly_income: float,
        employment_type: str,
        location: str,
        age: int,
        existing_liabilities: float,
    ) -> Dict[str, Any]:
        """
        Evaluate loan amount risk based on multiple factors.

        Args:
            loan_amount: Requested loan amount in ₹
            monthly_income: Monthly income
            employment_type: Type of employment
            location: Geographic location
            age: Applicant age
            existing_liabilities: Outstanding loans

        Returns:
            Dict with loan amount risk assessment
        """
        # Loan-to-Income (LTI) ratio
        annual_income = monthly_income * 12
        lti_ratio = loan_amount / annual_income if annual_income > 0 else 0
        lti_percentage = lti_ratio * 100

        # Maximum LTI threshold
        max_lti = ELIGIBILITY_CRITERIA["max_loan_to_income"]

        # Employment-based affordability
        emp_weight = EMPLOYMENT_WEIGHTS.get(employment_type, 0.75)

        # Location-based affordability
        loc_weight = LOCATION_WEIGHTS.get(location, 0.95)

        # Age-based affordability
        age_group = self._get_age_group(age)
        age_factor = AGE_RISK_FACTORS.get(age_group, 0.8)

        # Adjusted maximum loan amount based on factors
        adjusted_max_loan = annual_income * max_lti * emp_weight * loc_weight * age_factor

        # Total debt ratio (existing + new)
        total_debt = existing_liabilities + loan_amount
        total_debt_to_income = total_debt / annual_income if annual_income > 0 else 0

        # Loan amount risk classification
        if lti_percentage < 200:
            risk_score = 10
            risk_level = "Minimal"
            reasoning = "Loan amount is conservative relative to income"
        elif lti_percentage < 300:
            risk_score = 25
            risk_level = "Low"
            reasoning = "Loan amount is reasonable relative to income"
        elif lti_percentage < 400:
            risk_score = 40
            risk_level = "Medium"
            reasoning = "Loan amount is moderate; acceptable but monitor"
        elif lti_percentage < 500:
            risk_score = 60
            risk_level = "High"
            reasoning = "Loan amount is high relative to annual income"
        else:
            risk_score = 85
            risk_level = "Critical"
            reasoning = "Loan amount exceeds safe limits relative to income"

        # Loan repayment sustainability
        sustainability_factor = adjusted_max_loan / loan_amount if loan_amount > 0 else 1.0

        return {
            "loan_amount": loan_amount,
            "lti_ratio": round(lti_ratio, 4),
            "lti_percentage": round(lti_percentage, 2),
            "max_lti_threshold": max_lti,
            "is_within_lti_threshold": lti_percentage <= max_lti * 100,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "factors": {
                "annual_income": annual_income,
                "employment_affordability_weight": round(emp_weight, 3),
                "location_affordability_weight": round(loc_weight, 3),
                "age_affordability_factor": round(age_factor, 3),
                "adjusted_max_loan": round(adjusted_max_loan, 2),
                "sustainability_factor": round(sustainability_factor, 3),
                "total_debt_to_income": round(total_debt_to_income, 4),
                "total_debt_percentage": round(total_debt_to_income * 100, 2),
            },
            "reasoning": reasoning,
            "recommendation": self._get_loan_amount_recommendation(risk_level, sustainability_factor),
        }

    def detect_anomalies(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Detect anomalies and inconsistencies in applicant profile.

        Args:
            applicant_data: Complete applicant information

        Returns:
            Dict with detected anomalies and risk flags
        """
        anomalies = []
        risk_flags = []
        severity_scores = []

        # Extract fields
        monthly_income = applicant_data.get("monthly_income", 0)
        loan_amount = applicant_data.get("loan_amount", 0)
        credit_score = applicant_data.get("credit_score", 0)
        age = applicant_data.get("age", 0)
        tenure_months = applicant_data.get("tenure_months", 0)
        interest_rate = applicant_data.get("interest_rate", 0)
        employment_type = applicant_data.get("employment_type", "")
        location = applicant_data.get("location", "")
        existing_liabilities = applicant_data.get("existing_liabilities", 0)

        # Anomaly 1: Unusually high loan amount relative to income
        annual_income = monthly_income * 12
        lti = loan_amount / annual_income if annual_income > 0 else 0
        if lti > 8:
            anomalies.append(
                {
                    "type": "EXTREME_LOAN_TO_INCOME",
                    "description": f"Loan amount ({lti:.2f}x annual income) is extremely high",
                    "value": round(lti, 2),
                    "threshold": 5.0,
                    "severity": "Critical",
                }
            )
            risk_flags.append("EXTREME_LTI")
            severity_scores.append(90)

        # Anomaly 2: Very low credit score
        if credit_score < 550:
            anomalies.append(
                {
                    "type": "LOW_CREDIT_SCORE",
                    "description": f"Credit score {credit_score} is significantly below safe threshold",
                    "value": credit_score,
                    "threshold": 550,
                    "severity": "High",
                }
            )
            risk_flags.append("LOW_CREDIT")
            severity_scores.append(70)

        # Anomaly 3: High existing liabilities relative to new loan
        if existing_liabilities > loan_amount * 2:
            anomalies.append(
                {
                    "type": "HIGH_EXISTING_DEBT",
                    "description": f"Existing liabilities (₹{existing_liabilities:,.0f}) exceed 2x requested loan",
                    "value": existing_liabilities,
                    "threshold": loan_amount * 2,
                    "severity": "Medium",
                }
            )
            risk_flags.append("EXISTING_DEBT_BURDEN")
            severity_scores.append(50)

        # Anomaly 4: Very young applicant with high loan amount
        if age < 25 and loan_amount > annual_income * 3:
            anomalies.append(
                {
                    "type": "YOUNG_AGE_HIGH_LOAN",
                    "description": f"Age {age} with high loan amount may indicate income instability",
                    "value": age,
                    "threshold": 25,
                    "severity": "Medium",
                }
            )
            risk_flags.append("YOUTH_RISK")
            severity_scores.append(45)

        # Anomaly 5: Very old applicant with long tenure
        if age > 65 and tenure_months > 180:
            anomalies.append(
                {
                    "type": "ELDERLY_WITH_LONG_TENURE",
                    "description": f"Age {age} with {tenure_months}-month tenure extends into retirement",
                    "value": age,
                    "threshold": 65,
                    "severity": "Medium",
                }
            )
            risk_flags.append("RETIREMENT_TENURE_RISK")
            severity_scores.append(45)

        # Anomaly 6: Self-employed with very low credit score
        if employment_type in ["Self-Employed", "Freelancer"] and credit_score < 600:
            anomalies.append(
                {
                    "type": "SELF_EMPLOYED_LOW_CREDIT",
                    "description": f"Self-employed applicant with credit score {credit_score} indicates instability",
                    "value": credit_score,
                    "threshold": 600,
                    "severity": "High",
                }
            )
            risk_flags.append("SELF_EMPLOYED_RISK")
            severity_scores.append(65)

        # Anomaly 7: Rural location with high loan amount
        if location == "Rural" and loan_amount > annual_income * 4:
            anomalies.append(
                {
                    "type": "RURAL_HIGH_LOAN",
                    "description": f"Rural location with high loan ({loan_amount/annual_income:.1f}x income)",
                    "value": loan_amount,
                    "threshold": annual_income * 4,
                    "severity": "High",
                }
            )
            risk_flags.append("RURAL_LOAN_RISK")
            severity_scores.append(60)

        # Anomaly 8: Interest rate unusually high or low
        if interest_rate > 20:
            anomalies.append(
                {
                    "type": "HIGH_INTEREST_RATE",
                    "description": f"Interest rate {interest_rate}% is unusually high",
                    "value": interest_rate,
                    "threshold": 20,
                    "severity": "Medium",
                }
            )
            risk_flags.append("HIGH_INTEREST")
            severity_scores.append(40)
        elif interest_rate < 2:
            anomalies.append(
                {
                    "type": "LOW_INTEREST_RATE",
                    "description": f"Interest rate {interest_rate}% seems unrealistic; verify accuracy",
                    "value": interest_rate,
                    "threshold": 2,
                    "severity": "Low",
                }
            )
            risk_flags.append("LOW_INTEREST")
            severity_scores.append(20)

        # Anomaly 9: Income below minimum eligibility
        if monthly_income < ELIGIBILITY_CRITERIA["min_income"]:
            anomalies.append(
                {
                    "type": "INCOME_BELOW_MINIMUM",
                    "description": f"Monthly income (₹{monthly_income:,.0f}) below minimum requirement",
                    "value": monthly_income,
                    "threshold": ELIGIBILITY_CRITERIA["min_income"],
                    "severity": "Critical",
                }
            )
            risk_flags.append("INCOME_INELIGIBLE")
            severity_scores.append(85)

        # Anomaly 10: Inconsistent age and tenure
        if age < 30 and tenure_months > 240:
            anomalies.append(
                {
                    "type": "INCONSISTENT_AGE_TENURE",
                    "description": f"Age {age} with {tenure_months}-month loan (20 years) is unusual",
                    "value": tenure_months,
                    "threshold": 240,
                    "severity": "Low",
                }
            )
            risk_flags.append("AGE_TENURE_INCONSISTENCY")
            severity_scores.append(25)

        # Calculate overall anomaly risk score
        if severity_scores:
            overall_anomaly_score = sum(severity_scores) / len(severity_scores)
            anomaly_count = len(anomalies)
        else:
            overall_anomaly_score = 0
            anomaly_count = 0

        # Determine anomaly risk level
        if overall_anomaly_score < 20:
            anomaly_risk_level = "Minimal"
        elif overall_anomaly_score < 40:
            anomaly_risk_level = "Low"
        elif overall_anomaly_score < 60:
            anomaly_risk_level = "Medium"
        elif overall_anomaly_score < 80:
            anomaly_risk_level = "High"
        else:
            anomaly_risk_level = "Critical"

        return {
            "anomaly_count": anomaly_count,
            "anomaly_risk_score": round(overall_anomaly_score, 2),
            "anomaly_risk_level": anomaly_risk_level,
            "anomalies": anomalies,
            "risk_flags": risk_flags,
            "reasoning": self._generate_anomaly_reasoning(anomalies),
        }

    def generate_risk_analysis_summary(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Generate comprehensive financial risk analysis."""
        # Perform all risk analyses
        dti_analysis = self.analyze_debt_to_income(
            monthly_income=applicant_data["monthly_income"],
            existing_liabilities=applicant_data.get("existing_liabilities", 0),
            loan_amount=applicant_data["loan_amount"],
            tenure_months=applicant_data["tenure_months"],
            interest_rate=applicant_data["interest_rate"],
        )

        credit_risk = self.assess_credit_score_risk(
            credit_score=applicant_data["credit_score"],
            existing_liabilities=applicant_data.get("existing_liabilities", 0),
            monthly_income=applicant_data["monthly_income"],
            tenure_months=applicant_data["tenure_months"],
            loan_amount=applicant_data["loan_amount"],
            interest_rate=applicant_data["interest_rate"],
        )

        loan_amount_risk = self.evaluate_loan_amount_risk(
            loan_amount=applicant_data["loan_amount"],
            monthly_income=applicant_data["monthly_income"],
            employment_type=applicant_data["employment_type"],
            location=applicant_data["location"],
            age=applicant_data["age"],
            existing_liabilities=applicant_data.get("existing_liabilities", 0),
        )

        anomalies = self.detect_anomalies(applicant_data)

        # Calculate combined financial risk score
        dti_weight = 0.35
        credit_weight = 0.30
        loan_weight = 0.25
        anomaly_weight = 0.10

        combined_risk_score = (
            dti_analysis["risk_score"] * dti_weight
            + credit_risk["risk_score"] * credit_weight
            + loan_amount_risk["risk_score"] * loan_weight
            + anomalies["anomaly_risk_score"] * anomaly_weight
        )

        # Determine overall risk level
        if combined_risk_score < 20:
            overall_risk_level = "Minimal"
        elif combined_risk_score < 35:
            overall_risk_level = "Low"
        elif combined_risk_score < 50:
            overall_risk_level = "Medium"
        elif combined_risk_score < 70:
            overall_risk_level = "High"
        else:
            overall_risk_level = "Critical"

        # Generate comprehensive reasoning
        reasoning_points = []

        # DTI reasoning
        if dti_analysis["risk_level"] in ["High", "Critical"]:
            reasoning_points.append(
                f"DTI ratio ({dti_analysis['dti_percentage']:.2f}%) exceeds recommended levels"
            )
        else:
            reasoning_points.append(
                f"DTI ratio ({dti_analysis['dti_percentage']:.2f}%) is within safe limits"
            )

        # Credit reasoning
        if credit_risk["risk_level"] in ["High", "Critical"]:
            reasoning_points.append(
                f"Credit history is concerning (Score: {credit_risk['credit_score']}, Risk: {credit_risk['risk_level']})"
            )
        else:
            reasoning_points.append(
                f"Credit history is positive (Score: {credit_risk['credit_score']}, Category: {credit_risk['credit_score_category']})"
            )

        # Loan amount reasoning
        if loan_amount_risk["risk_level"] in ["High", "Critical"]:
            reasoning_points.append(
                f"Loan amount is aggressive relative to income (LTI: {loan_amount_risk['lti_percentage']:.2f}%)"
            )
        else:
            reasoning_points.append(
                f"Loan amount is reasonable relative to income (LTI: {loan_amount_risk['lti_percentage']:.2f}%)"
            )

        # Anomaly reasoning
        if anomalies["anomaly_count"] > 0:
            reasoning_points.append(
                f"Detected {anomalies['anomaly_count']} profile anomalies requiring investigation"
            )

        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "dti_analysis": dti_analysis,
            "credit_score_risk": credit_risk,
            "loan_amount_risk": loan_amount_risk,
            "anomaly_detection": anomalies,
            "combined_financial_risk_score": round(combined_risk_score, 2),
            "overall_risk_level": overall_risk_level,
            "reasoning": " | ".join(reasoning_points),
            "recommendation": self._get_final_recommendation(
                overall_risk_level, combined_risk_score
            ),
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

    def _get_credit_recommendation(self, risk_level: str) -> str:
        """Get credit risk recommendation"""
        recommendations = {
            "Minimal": "Excellent credit profile; no concerns",
            "Low": "Good credit profile; acceptable terms",
            "Medium": "Fair credit profile; monitor payments",
            "High": "Concerning credit history; require enhanced monitoring",
            "Critical": "Poor credit history; recommend rejection or higher interest rate",
        }
        return recommendations.get(risk_level, "Review credit profile manually")

    def _get_loan_amount_recommendation(self, risk_level: str, sustainability: float) -> str:
        """Get loan amount recommendation"""
        if risk_level == "Minimal":
            return "Loan amount is sustainable"
        elif risk_level == "Low":
            return "Loan amount is reasonable and sustainable"
        elif risk_level == "Medium":
            return "Loan amount is acceptable but monitor debt capacity"
        elif risk_level == "High":
            return "Loan amount is high; consider reducing amount or increasing tenure"
        else:
            if sustainability < 0.8:
                return "Loan amount exceeds sustainable limits; recommend rejection or restructuring"
            else:
                return "Loan amount is at critical levels; immediate mitigation required"

    def _generate_anomaly_reasoning(self, anomalies: list) -> str:
        """Generate reasoning for detected anomalies"""
        if not anomalies:
            return "No significant anomalies detected in applicant profile"

        critical = [a for a in anomalies if a["severity"] == "Critical"]
        high = [a for a in anomalies if a["severity"] == "High"]
        medium = [a for a in anomalies if a["severity"] == "Medium"]

        reasoning = []
        if critical:
            reasoning.append(
                f"{len(critical)} critical anomalies detected: {', '.join([a['type'] for a in critical])}"
            )
        if high:
            reasoning.append(
                f"{len(high)} high-severity anomalies: {', '.join([a['type'] for a in high[:2]])}"
            )
        if medium and len(reasoning) < 2:
            reasoning.append(
                f"{len(medium)} medium-severity anomalies requiring investigation"
            )

        return "; ".join(reasoning) if reasoning else "Multiple anomalies detected"

    def _get_final_recommendation(self, risk_level: str, risk_score: float) -> str:
        """Get final lending recommendation"""
        if risk_level == "Minimal":
            return "✅ APPROVE - Very low financial risk applicant"
        elif risk_level == "Low":
            return "✅ APPROVE - Low financial risk; favorable terms recommended"
        elif risk_level == "Medium":
            return "⚠️ CONDITIONAL APPROVAL - Moderate risk; standard terms with monitoring"
        elif risk_level == "High":
            return "❌ REQUIRE MITIGATION - High financial risk; enhanced security needed"
        else:
            return "🛑 RECOMMEND REJECTION - Critical financial risk; unacceptable exposure"
