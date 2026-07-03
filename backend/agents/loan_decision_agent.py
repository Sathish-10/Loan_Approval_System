"""
Loan Decision Agent for comprehensive lending decisions.

Synthesizes decisions from multiple analysis agents:
- Applicant Profile Agent (income, employment, credit)
- Financial Risk Analysis Agent (DTI, credit risk, loan risk)

Produces final lending decisions with confidence levels and detailed reasoning.
"""

import sys
from pathlib import Path
from typing import Dict, Any
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.agents.applicant_profile_agent import ApplicantProfileAgent
from backend.agents.financial_risk_agent import FinancialRiskAnalysisAgent
from config import ELIGIBILITY_CRITERIA


class DecisionStatus(str, Enum):
    """Final lending decision status"""

    APPROVED = "Approved"
    CONDITIONAL_APPROVAL = "Conditional Approval"
    REVIEW_REQUIRED = "Review Required"
    REJECTED = "Rejected"


class LoanDecisionAgent:
    """
    Intelligent agent for comprehensive lending decisions.
    Synthesizes insights from profile and risk analysis agents.
    Produces final lending decisions with confidence levels.
    """

    def __init__(self):
        """Initialize the decision agent with sub-agents"""
        self.profile_agent = ApplicantProfileAgent()
        self.risk_agent = FinancialRiskAnalysisAgent()

    def make_lending_decision(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Make comprehensive lending decision synthesizing all analyses.

        Args:
            applicant_data: Complete applicant information

        Returns:
            Dict with classification, risk score, confidence, factors, explanation
        """
        # Get analyses from both agents
        profile_analysis = self.profile_agent.generate_profile_summary(applicant_data)
        risk_analysis = self.risk_agent.generate_risk_analysis_summary(applicant_data)

        # Extract key metrics
        profile_risk_score = profile_analysis["overall_risk_score"]
        profile_risk_level = profile_analysis["overall_risk_level"]

        financial_risk_score = risk_analysis["combined_financial_risk_score"]
        financial_risk_level = risk_analysis["overall_risk_level"]

        # Calculate combined risk score (50/50 weighting)
        combined_risk_score = (profile_risk_score * 0.5) + (financial_risk_score * 0.5)

        # Check eligibility criteria
        is_eligible = self._check_eligibility(applicant_data, risk_analysis)

        # Determine decision classification
        decision = self._determine_decision(
            combined_risk_score, profile_risk_level, financial_risk_level, is_eligible
        )

        # Calculate confidence level
        confidence = self._calculate_confidence(
            profile_analysis, risk_analysis, combined_risk_score
        )

        # Identify key decision factors
        key_factors = self._identify_key_factors(
            applicant_data, profile_analysis, risk_analysis
        )

        # Generate detailed explanation
        explanation = self._generate_explanation(
            decision,
            combined_risk_score,
            profile_analysis,
            risk_analysis,
            key_factors,
            is_eligible,
        )

        # Determine approval conditions if applicable
        approval_conditions = self._determine_approval_conditions(
            decision, risk_analysis, applicant_data
        )

        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "decision": decision,
            "risk_score": round(combined_risk_score, 2),
            "risk_level": self._get_risk_level_from_score(combined_risk_score),
            "confidence_level": round(confidence, 2),
            "confidence_percentage": round(confidence * 100, 1),
            "is_eligible": is_eligible,
            "key_decision_factors": key_factors,
            "explanation": explanation,
            "approval_conditions": approval_conditions,
            "sub_analyses": {
                "profile_analysis": {
                    "risk_score": profile_risk_score,
                    "risk_level": profile_risk_level,
                    "summary": profile_analysis.get("summary_recommendation", ""),
                },
                "financial_analysis": {
                    "risk_score": financial_risk_score,
                    "risk_level": financial_risk_level,
                    "summary": risk_analysis.get("recommendation", ""),
                },
            },
            "recommended_loan_amount": self._calculate_recommended_loan_amount(
                applicant_data, risk_analysis
            ),
            "recommended_interest_rate": self._calculate_recommended_interest_rate(
                combined_risk_score, applicant_data.get("interest_rate", 8.5)
            ),
        }

    def get_decision_rationale(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed rationale behind the decision."""
        decision = self.make_lending_decision(applicant_data)

        profile_analysis = self.profile_agent.generate_profile_summary(applicant_data)
        risk_analysis = self.risk_agent.generate_risk_analysis_summary(applicant_data)

        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "decision": decision["decision"],
            "rationale": {
                "overall_risk_score": decision["risk_score"],
                "combined_from": {
                    "profile_risk_score": profile_analysis["overall_risk_score"],
                    "financial_risk_score": risk_analysis["combined_financial_risk_score"],
                    "weighting": "50% each",
                },
                "eligibility_status": decision["is_eligible"],
                "confidence": decision["confidence_level"],
            },
            "profile_insights": {
                "income_stability": profile_analysis["income_stability"]["level"],
                "employment_risk": profile_analysis["employment_risk"]["risk_level"],
                "credit_history": profile_analysis["credit_history"]["category"],
                "application_completeness": profile_analysis["application_completeness"][
                    "completeness_score"
                ],
            },
            "financial_insights": {
                "dti_ratio": risk_analysis["dti_analysis"]["dti_percentage"],
                "dti_risk": risk_analysis["dti_analysis"]["risk_level"],
                "credit_risk": risk_analysis["credit_score_risk"]["risk_level"],
                "default_probability": risk_analysis["credit_score_risk"]["factors"][
                    "historical_default_probability"
                ],
                "loan_risk": risk_analysis["loan_amount_risk"]["risk_level"],
                "anomalies_detected": risk_analysis["anomaly_detection"]["anomaly_count"],
            },
            "key_factors": decision["key_decision_factors"],
            "approval_conditions": decision["approval_conditions"],
            "alternative_recommendations": self._generate_alternatives(
                applicant_data, decision, profile_analysis, risk_analysis
            ),
        }

    def compare_applicants(
        self, applicants_data: list
    ) -> Dict[str, Any]:
        """
        Compare multiple applicants for portfolio analysis.

        Args:
            applicants_data: List of applicant dictionaries

        Returns:
            Dict with comparative analysis
        """
        if not applicants_data:
            return {"error": "No applicants provided"}

        decisions = []
        for applicant in applicants_data:
            decision = self.make_lending_decision(applicant)
            decisions.append(decision)

        # Calculate statistics
        approved = sum(
            1
            for d in decisions
            if d["decision"] in ["Approved", "Conditional Approval"]
        )
        rejected = sum(1 for d in decisions if d["decision"] == "Rejected")
        review = sum(1 for d in decisions if d["decision"] == "Review Required")

        avg_risk_score = sum(d["risk_score"] for d in decisions) / len(decisions)
        avg_confidence = sum(d["confidence_level"] for d in decisions) / len(decisions)

        return {
            "total_applicants": len(applicants_data),
            "decisions": decisions,
            "summary": {
                "approved": approved,
                "approved_percentage": round((approved / len(decisions)) * 100, 1),
                "conditional": sum(1 for d in decisions if d["decision"] == "Conditional Approval"),
                "review_required": review,
                "rejected": rejected,
                "rejected_percentage": round((rejected / len(decisions)) * 100, 1),
            },
            "statistics": {
                "average_risk_score": round(avg_risk_score, 2),
                "average_confidence": round(avg_confidence, 2),
                "min_risk_score": min(d["risk_score"] for d in decisions),
                "max_risk_score": max(d["risk_score"] for d in decisions),
            },
            "portfolio_insights": self._generate_portfolio_insights(decisions),
        }

    # ============================================================================
    # Helper Methods
    # ============================================================================

    def _check_eligibility(
        self, applicant_data: Dict[str, Any], risk_analysis: Dict[str, Any]
    ) -> bool:
        """Check if applicant meets minimum eligibility criteria."""
        credit_score = applicant_data.get("credit_score", 0)
        monthly_income = applicant_data.get("monthly_income", 0)
        dti_percentage = risk_analysis["dti_analysis"]["dti_percentage"]
        lti_percentage = risk_analysis["loan_amount_risk"]["lti_percentage"]

        # Check criteria
        min_credit = ELIGIBILITY_CRITERIA.get("min_credit_score", 550)
        min_income = ELIGIBILITY_CRITERIA.get("min_income", 15000)
        max_dti = ELIGIBILITY_CRITERIA.get("max_debt_to_income", 0.45) * 100
        max_lti = ELIGIBILITY_CRITERIA.get("max_loan_to_income", 5.0) * 100

        return (
            credit_score >= min_credit
            and monthly_income >= min_income
            and dti_percentage <= max_dti
            and lti_percentage <= max_lti
        )

    def _determine_decision(
        self,
        combined_risk_score: float,
        profile_risk_level: str,
        financial_risk_level: str,
        is_eligible: bool,
    ) -> str:
        """Determine final lending decision based on all factors."""
        # Ineligible applicants are rejected
        if not is_eligible:
            return DecisionStatus.REJECTED.value

        # Decision logic based on combined risk score
        if combined_risk_score < 25:
            return DecisionStatus.APPROVED.value
        elif combined_risk_score < 40:
            # Check sub-agent risk levels
            if profile_risk_level == "Minimal" and financial_risk_level in [
                "Minimal",
                "Low",
            ]:
                return DecisionStatus.APPROVED.value
            else:
                return DecisionStatus.CONDITIONAL_APPROVAL.value
        elif combined_risk_score < 55:
            # Medium risk requires review or conditions
            if profile_risk_level in ["Minimal", "Low"] or financial_risk_level in [
                "Minimal",
                "Low",
            ]:
                return DecisionStatus.CONDITIONAL_APPROVAL.value
            else:
                return DecisionStatus.REVIEW_REQUIRED.value
        elif combined_risk_score < 70:
            return DecisionStatus.REVIEW_REQUIRED.value
        else:
            return DecisionStatus.REJECTED.value

    def _calculate_confidence(
        self,
        profile_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
        combined_risk_score: float,
    ) -> float:
        """
        Calculate confidence level for the decision.
        Higher confidence when analyses agree; lower when they diverge.
        """
        profile_score = profile_analysis["overall_risk_score"]
        financial_score = risk_analysis["combined_financial_risk_score"]

        # Score divergence (normalized to 0-1)
        score_divergence = abs(profile_score - financial_score) / 100

        # Confidence based on score agreement
        score_agreement_confidence = 1 - score_divergence

        # Confidence based on completeness
        completeness = profile_analysis["application_completeness"]["completeness_score"]
        completeness_confidence = min(completeness / 100, 1.0)

        # Confidence based on anomalies
        anomaly_count = risk_analysis["anomaly_detection"]["anomaly_count"]
        anomaly_confidence = max(0, 1 - (anomaly_count * 0.1))

        # Weighted average
        confidence = (
            score_agreement_confidence * 0.4
            + completeness_confidence * 0.35
            + anomaly_confidence * 0.25
        )

        return min(max(confidence, 0.0), 1.0)

    def _identify_key_factors(
        self,
        applicant_data: Dict[str, Any],
        profile_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
    ) -> list:
        """Identify key factors that influenced the decision."""
        factors = []

        # Positive factors
        if profile_analysis["income_stability"]["level"] in ["High", "Excellent"]:
            factors.append(
                {
                    "factor": "Strong Income Stability",
                    "impact": "Positive",
                    "weight": "High",
                    "description": f"{profile_analysis['income_stability']['level']} income stability score",
                }
            )

        if profile_analysis["employment_risk"]["risk_level"] in ["Minimal", "Low"]:
            factors.append(
                {
                    "factor": "Stable Employment",
                    "impact": "Positive",
                    "weight": "High",
                    "description": f"{applicant_data['employment_type']} employment with {profile_analysis['employment_risk']['risk_level']} risk",
                }
            )

        if profile_analysis["credit_history"]["category"] in ["Excellent", "Good"]:
            factors.append(
                {
                    "factor": "Good Credit History",
                    "impact": "Positive",
                    "weight": "High",
                    "description": f"{profile_analysis['credit_history']['category']} credit score ({applicant_data['credit_score']})",
                }
            )

        # Negative factors
        if risk_analysis["dti_analysis"]["risk_level"] in ["High", "Critical"]:
            factors.append(
                {
                    "factor": "High Debt Burden",
                    "impact": "Negative",
                    "weight": "High",
                    "description": f"DTI ratio at {risk_analysis['dti_analysis']['dti_percentage']:.1f}%",
                }
            )

        if risk_analysis["anomaly_detection"]["anomaly_count"] > 0:
            factors.append(
                {
                    "factor": "Profile Anomalies Detected",
                    "impact": "Negative",
                    "weight": "Medium",
                    "description": f"{risk_analysis['anomaly_detection']['anomaly_count']} anomalies found: {', '.join(risk_analysis['anomaly_detection']['risk_flags'][:3])}",
                }
            )

        if risk_analysis["credit_score_risk"]["risk_level"] in ["High", "Critical"]:
            factors.append(
                {
                    "factor": "Credit Risk",
                    "impact": "Negative",
                    "weight": "High",
                    "description": f"{risk_analysis['credit_score_risk']['factors']['historical_default_probability']}% historical default probability",
                }
            )

        # Neutral/informational factors
        if applicant_data.get("location") == "Rural":
            factors.append(
                {
                    "factor": "Rural Location",
                    "impact": "Neutral",
                    "weight": "Low",
                    "description": "Applicant in rural area (may have higher income volatility)",
                }
            )

        if applicant_data.get("existing_liabilities", 0) > 0:
            factors.append(
                {
                    "factor": "Existing Debt Obligations",
                    "impact": "Neutral",
                    "weight": "Medium",
                    "description": f"₹{applicant_data['existing_liabilities']:,} in existing liabilities",
                }
            )

        return factors

    def _determine_approval_conditions(
        self, decision: str, risk_analysis: Dict[str, Any], applicant_data: Dict[str, Any]
    ) -> list:
        """Determine conditions for approval if applicable."""
        conditions = []

        if decision in [
            DecisionStatus.CONDITIONAL_APPROVAL.value,
            DecisionStatus.APPROVED.value,
        ]:
            # DTI-based conditions
            dti_pct = risk_analysis["dti_analysis"]["dti_percentage"]
            if dti_pct > 40:
                conditions.append(
                    {
                        "condition": "DTI Monitoring",
                        "detail": f"DTI at {dti_pct:.1f}% - requires quarterly income verification",
                        "priority": "High",
                    }
                )

            # Anomaly-based conditions
            if risk_analysis["anomaly_detection"]["anomaly_count"] > 0:
                conditions.append(
                    {
                        "condition": "Enhanced Verification",
                        "detail": f"Verify reported {risk_analysis['anomaly_detection']['anomaly_count']} flagged items",
                        "priority": "Medium",
                    }
                )

            # Credit trend conditions
            if (
                risk_analysis["credit_score_risk"]["factors"]["credit_trend"]
                == "Declining"
            ):
                conditions.append(
                    {
                        "condition": "Credit Monitoring",
                        "detail": "Credit trend declining - monitor payment history",
                        "priority": "Medium",
                    }
                )

            # High loan amount conditions
            if risk_analysis["loan_amount_risk"]["lti_percentage"] > 400:
                conditions.append(
                    {
                        "condition": "Collateral Requirement",
                        "detail": "High LTI ratio - consider requiring collateral or guarantor",
                        "priority": "High",
                    }
                )

            # Tenure-based conditions
            if applicant_data.get("tenure_months", 0) > 180:
                conditions.append(
                    {
                        "condition": "Extended Tenure Approval",
                        "detail": f"{applicant_data['tenure_months']} month tenure - ensure EMI is affordable",
                        "priority": "Low",
                    }
                )

        return conditions

    def _generate_explanation(
        self,
        decision: str,
        risk_score: float,
        profile_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
        key_factors: list,
        is_eligible: bool,
    ) -> str:
        """Generate detailed explanation for the decision."""
        lines = []

        # Decision line
        if decision == DecisionStatus.APPROVED.value:
            lines.append(
                f"✅ APPROVED: Applicant is a low-risk borrower with strong financial profile (Risk Score: {risk_score}/100)"
            )
        elif decision == DecisionStatus.CONDITIONAL_APPROVAL.value:
            lines.append(
                f"⚠️ CONDITIONAL APPROVAL: Applicant approved with conditions (Risk Score: {risk_score}/100)"
            )
        elif decision == DecisionStatus.REVIEW_REQUIRED.value:
            lines.append(
                f"🔍 REVIEW REQUIRED: Additional review needed due to moderate-to-high risk (Risk Score: {risk_score}/100)"
            )
        else:
            lines.append(
                f"❌ REJECTED: Applicant does not meet lending criteria (Risk Score: {risk_score}/100)"
            )

        # Eligibility statement
        if not is_eligible:
            lines.append(
                "Ineligible: Fails to meet minimum eligibility criteria (credit score, income, DTI, or LTI)"
            )
            return " | ".join(lines)

        # Key strengths
        positive_factors = [f for f in key_factors if f["impact"] == "Positive"]
        if positive_factors:
            strengths = ", ".join([f["factor"] for f in positive_factors])
            lines.append(f"Key Strengths: {strengths}")

        # Key concerns
        negative_factors = [f for f in key_factors if f["impact"] == "Negative"]
        if negative_factors:
            concerns = ", ".join([f["factor"] for f in negative_factors])
            lines.append(f"Key Concerns: {concerns}")

        # Risk summary
        profile_level = profile_analysis["overall_risk_level"]
        financial_level = risk_analysis["overall_risk_level"]
        lines.append(
            f"Risk Profile: Profile analysis shows {profile_level} risk, Financial analysis shows {financial_level} risk"
        )

        return " | ".join(lines)

    def _calculate_recommended_loan_amount(
        self, applicant_data: Dict[str, Any], risk_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate recommended loan amount adjustments."""
        current_loan = applicant_data.get("loan_amount", 0)
        annual_income = applicant_data.get("monthly_income", 0) * 12
        lti = risk_analysis["loan_amount_risk"]["lti_percentage"]

        # Calculate sustainable loan amount
        max_lti = ELIGIBILITY_CRITERIA.get("max_loan_to_income", 5.0) * 100
        sustainable_loan = (max_lti / 100) * annual_income

        recommendation = {
            "current_loan_amount": current_loan,
            "recommended_loan_amount": round(sustainable_loan, 2),
            "difference": round(sustainable_loan - current_loan, 2),
            "recommendation": "Maintain" if lti <= max_lti else "Reduce",
        }

        if lti > max_lti:
            reduction_pct = ((lti - max_lti) / lti) * 100
            recommendation["reduction_percentage"] = round(reduction_pct, 1)

        return recommendation

    def _calculate_recommended_interest_rate(
        self, risk_score: float, current_rate: float
    ) -> Dict[str, Any]:
        """Calculate recommended interest rate based on risk profile."""
        # Base rate adjustment based on risk score
        if risk_score < 25:
            rate_adjustment = -0.5  # 0.5% discount for low risk
            interpretation = "Premium rate - low risk"
        elif risk_score < 40:
            rate_adjustment = 0.0
            interpretation = "Standard rate"
        elif risk_score < 55:
            rate_adjustment = 0.5
            interpretation = "Standard rate with risk premium"
        elif risk_score < 70:
            rate_adjustment = 1.0
            interpretation = "Higher rate - elevated risk"
        else:
            rate_adjustment = 1.5
            interpretation = "Highest rate - high risk"

        recommended_rate = current_rate + rate_adjustment

        return {
            "current_rate": current_rate,
            "recommended_rate": round(recommended_rate, 2),
            "rate_adjustment": rate_adjustment,
            "interpretation": interpretation,
        }

    def _get_risk_level_from_score(self, score: float) -> str:
        """Get risk level category from numeric score."""
        if score < 20:
            return "Minimal"
        elif score < 35:
            return "Low"
        elif score < 50:
            return "Medium"
        elif score < 70:
            return "High"
        else:
            return "Critical"

    def _generate_alternatives(
        self,
        applicant_data: Dict[str, Any],
        decision: Dict[str, Any],
        profile_analysis: Dict[str, Any],
        risk_analysis: Dict[str, Any],
    ) -> list:
        """Generate alternative recommendations for the applicant."""
        alternatives = []

        # If rejected, suggest path to acceptance
        if decision["decision"] == DecisionStatus.REJECTED.value:
            if not decision["is_eligible"]:
                if applicant_data.get("credit_score", 0) < 550:
                    alternatives.append(
                        {
                            "scenario": "Improve Credit Score",
                            "action": "Applicant should work on improving credit score to at least 550",
                            "estimated_impact": "Could move to Conditional Approval",
                        }
                    )
                if applicant_data.get("monthly_income", 0) < 15000:
                    alternatives.append(
                        {
                            "scenario": "Increase Income",
                            "action": "Applicant should increase monthly income to at least ₹15,000",
                            "estimated_impact": "Could move to Review Required",
                        }
                    )

        # If conditional or review, suggest improvements
        elif decision["decision"] in [
            DecisionStatus.CONDITIONAL_APPROVAL.value,
            DecisionStatus.REVIEW_REQUIRED.value,
        ]:
            if risk_analysis["dti_analysis"]["risk_level"] in ["High", "Critical"]:
                alternatives.append(
                    {
                        "scenario": "Reduce Loan Amount",
                        "action": "Request lower loan amount to reduce DTI ratio",
                        "estimated_impact": f"Could reduce DTI from {risk_analysis['dti_analysis']['dti_percentage']:.1f}% to acceptable level",
                    }
                )

            if risk_analysis["anomaly_detection"]["anomaly_count"] > 0:
                alternatives.append(
                    {
                        "scenario": "Clarify Anomalies",
                        "action": f"Provide documentation for {', '.join(risk_analysis['anomaly_detection']['risk_flags'][:2])}",
                        "estimated_impact": "Could increase confidence and move to Approval",
                    }
                )

        # Always suggest monitoring
        alternatives.append(
            {
                "scenario": "Regular Monitoring",
                "action": "If approved, implement quarterly financial review",
                "estimated_impact": "Mitigates risk of payment default",
            }
        )

        return alternatives

    def _generate_portfolio_insights(self, decisions: list) -> Dict[str, Any]:
        """Generate insights from portfolio of applicants."""
        low_risk = sum(1 for d in decisions if d["risk_score"] < 35)
        high_risk = sum(1 for d in decisions if d["risk_score"] > 60)

        avg_loan_amount = sum(
            d["sub_analyses"]["financial_analysis"].get("loan_amount", 0)
            for d in decisions
        ) / len(decisions)

        return {
            "portfolio_composition": {
                "low_risk_percentage": round((low_risk / len(decisions)) * 100, 1),
                "high_risk_percentage": round((high_risk / len(decisions)) * 100, 1),
            },
            "risk_distribution": "Well-balanced" if low_risk > high_risk else "Risk-heavy",
            "recommendations": [
                "Monitor high-risk applicants quarterly"
                if high_risk > len(decisions) * 0.2
                else "Portfolio risk is well-managed",
                "Diversify risk across employment types"
                if high_risk / len(decisions) > 0.3
                else "Risk distribution is good",
            ],
        }
