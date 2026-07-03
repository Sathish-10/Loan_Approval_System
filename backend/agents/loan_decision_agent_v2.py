"""
Loan Decision Agent v2 - LangGraph Implementation

Uses Claude Sonnet LLM with LangGraph to synthesize profile and financial analyses
into comprehensive lending decisions.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from backend.llm_config import get_llm_with_temp, TEMPERATURE_SETTINGS
from backend.agents.state import ApplicantData, ApplicantProfileState, FinancialRiskState, LoanDecisionState
from backend.agents.prompts import LOAN_DECISION_SYNTHESIS_PROMPT
from backend.agents.applicant_profile_agent_v2 import ApplicantProfileAgentV2
from backend.agents.financial_risk_agent_v2 import FinancialRiskAnalysisAgentV2
from config import ELIGIBILITY_CRITERIA


def gather_analyses_node(state: LoanDecisionState) -> LoanDecisionState:
    """Gather profile and financial analyses."""
    if not state.applicant_data:
        return state

    try:
        # Get profile analysis
        profile_agent = ApplicantProfileAgentV2()
        profile_dict = profile_agent.generate_profile_summary(state.applicant_data.dict())

        # Get financial analysis
        risk_agent = FinancialRiskAnalysisAgentV2()
        financial_dict = risk_agent.generate_risk_analysis_summary(state.applicant_data.dict())

        # Convert to state objects (simplified)
        state.profile_analysis = ApplicantProfileState(
            applicant_data=state.applicant_data,
            overall_risk_score=profile_dict.get("overall_risk_score", 0),
            overall_risk_level=profile_dict.get("overall_risk_level", ""),
        )

        state.financial_analysis = FinancialRiskState(
            applicant_data=state.applicant_data,
            combined_financial_risk_score=financial_dict.get("combined_financial_risk_score", 0),
            overall_risk_level=financial_dict.get("overall_risk_level", ""),
        )
    except Exception as e:
        state.llm_synthesis = f"Analysis gathering error: {str(e)}"

    return state


def check_eligibility_node(state: LoanDecisionState) -> LoanDecisionState:
    """Check eligibility criteria."""
    if not state.profile_analysis or not state.financial_analysis:
        return state

    data = state.applicant_data
    credit_score = data.credit_score
    monthly_income = data.monthly_income

    # Get DTI and LTI from analyses
    dti_pct = 0
    lti_pct = 0

    if state.financial_analysis.dti_analysis:
        dti_pct = state.financial_analysis.dti_analysis.dti_percentage
    if state.financial_analysis.loan_amount_risk:
        lti_pct = state.financial_analysis.loan_amount_risk.lti_percentage

    min_credit = ELIGIBILITY_CRITERIA.get("min_credit_score", 550)
    min_income = ELIGIBILITY_CRITERIA.get("min_income", 15000)
    max_dti = ELIGIBILITY_CRITERIA.get("max_debt_to_income", 0.45) * 100
    max_lti = ELIGIBILITY_CRITERIA.get("max_loan_to_income", 5.0) * 100

    state.is_eligible = (
        credit_score >= min_credit and
        monthly_income >= min_income and
        dti_pct <= max_dti and
        lti_pct <= max_lti
    )

    return state


def synthesize_decision_node(state: LoanDecisionState) -> LoanDecisionState:
    """Synthesize analyses using LLM."""
    if not state.profile_analysis or not state.financial_analysis:
        return state

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["decision"])

    profile_score = state.profile_analysis.overall_risk_score
    profile_level = state.profile_analysis.overall_risk_level
    financial_score = state.financial_analysis.combined_financial_risk_score
    financial_level = state.financial_analysis.overall_risk_level

    # Get additional details if available
    income_stability = "Unknown"
    employment_risk_level = "Unknown"
    credit_category = "Unknown"

    if hasattr(state.profile_analysis, 'income_stability') and state.profile_analysis.income_stability:
        income_stability = state.profile_analysis.income_stability.get("level", "Unknown")
    if hasattr(state.profile_analysis, 'employment_risk') and state.profile_analysis.employment_risk:
        employment_risk_level = state.profile_analysis.employment_risk.get("risk_level", "Unknown")
    if hasattr(state.profile_analysis, 'credit_history') and state.profile_analysis.credit_history:
        credit_category = state.profile_analysis.credit_history.get("category", "Unknown")

    dti_pct = 0
    lti_pct = 0
    anomaly_count = 0

    if state.financial_analysis.dti_analysis:
        dti_pct = state.financial_analysis.dti_analysis.dti_percentage
    if state.financial_analysis.loan_amount_risk:
        lti_pct = state.financial_analysis.loan_amount_risk.lti_percentage
    if state.financial_analysis.anomaly_detection:
        anomaly_count = state.financial_analysis.anomaly_detection.anomaly_count

    prompt_text = LOAN_DECISION_SYNTHESIS_PROMPT.format(
        profile_risk_score=profile_score,
        profile_risk_level=profile_level,
        income_stability=income_stability,
        employment_risk_level=employment_risk_level,
        credit_category=credit_category,
        financial_risk_score=financial_score,
        financial_risk_level=financial_level,
        dti_percentage=dti_pct,
        credit_score=state.applicant_data.credit_score,
        lti_percentage=lti_pct,
        anomaly_count=anomaly_count,
        is_eligible=state.is_eligible,
    )

    try:
        response = llm.invoke([HumanMessage(content=prompt_text)])
        response_text = response.content

        # Extract JSON
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0]
        else:
            json_str = response_text

        decision_dict = json.loads(json_str)
        state.decision = decision_dict.get("decision", "Review Required")
        state.confidence_level = decision_dict.get("confidence_level", 0.5)
        state.confidence_percentage = state.confidence_level * 100
        state.explanation = decision_dict.get("explanation", "")
        state.key_decision_factors = decision_dict.get("key_factors", [])
        state.approval_conditions = decision_dict.get("conditions", [])
        state.llm_synthesis = "Decision synthesized successfully"
    except Exception as e:
        state.llm_synthesis = f"Decision synthesis error: {str(e)}"
        state.decision = "Review Required"
        state.confidence_level = 0.3

    # Calculate combined risk score
    state.risk_score = round((profile_score * 0.5) + (financial_score * 0.5), 2)
    state.risk_level = _get_risk_level_from_score(state.risk_score)

    return state


def calculate_recommendations_node(state: LoanDecisionState) -> LoanDecisionState:
    """Calculate loan amount and interest rate recommendations."""
    data = state.applicant_data
    annual_income = data.monthly_income * 12
    max_lti = ELIGIBILITY_CRITERIA.get("max_loan_to_income", 5.0)

    # Recommended loan amount
    sustainable_loan = (max_lti * 100 / 100) * annual_income
    current_lti = data.loan_amount / annual_income if annual_income > 0 else 0

    state.recommended_loan_amount = {
        "current_loan_amount": data.loan_amount,
        "recommended_loan_amount": round(sustainable_loan, 2),
        "difference": round(sustainable_loan - data.loan_amount, 2),
        "recommendation": "Maintain" if current_lti <= max_lti else "Reduce",
    }

    # Recommended interest rate
    risk_score = state.risk_score
    current_rate = data.interest_rate

    if risk_score < 25:
        rate_adjustment = -0.5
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

    state.recommended_interest_rate = {
        "current_rate": current_rate,
        "recommended_rate": round(current_rate + rate_adjustment, 2),
        "rate_adjustment": rate_adjustment,
        "interpretation": interpretation,
    }

    return state


def _get_risk_level_from_score(score: float) -> str:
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


def create_loan_decision_graph():
    """Create LangGraph for loan decision."""
    graph = StateGraph(LoanDecisionState)

    # Add nodes
    graph.add_node("gather_analyses", gather_analyses_node)
    graph.add_node("check_eligibility", check_eligibility_node)
    graph.add_node("synthesize_decision", synthesize_decision_node)
    graph.add_node("calculate_recommendations", calculate_recommendations_node)

    # Add edges
    graph.add_edge("gather_analyses", "check_eligibility")
    graph.add_edge("check_eligibility", "synthesize_decision")
    graph.add_edge("synthesize_decision", "calculate_recommendations")
    graph.add_edge("calculate_recommendations", END)

    graph.set_entry_point("gather_analyses")

    return graph.compile()


class LoanDecisionAgentV2:
    """
    Loan Decision Agent using LangGraph and Claude Sonnet.
    Synthesizes all analyses into comprehensive lending decisions.
    """

    def __init__(self):
        """Initialize the agent with compiled graph."""
        self.graph = create_loan_decision_graph()

    def make_lending_decision(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Make comprehensive lending decision."""
        # Create initial state
        state = LoanDecisionState(
            applicant_data=ApplicantData(**applicant_data)
        )

        # Run graph
        final_state = self.graph.invoke(state)

        # Handle both dict and state object responses
        if isinstance(final_state, dict):
            decision = final_state.get("decision", "Review Required")
            risk_score = final_state.get("risk_score", 50)
            risk_level = final_state.get("risk_level", "Medium")
            confidence = final_state.get("confidence_level", 0.5)
            is_eligible = final_state.get("is_eligible", False)
            key_factors = final_state.get("key_decision_factors", [])
            explanation = final_state.get("explanation", "")
            conditions = final_state.get("approval_conditions", [])
            loan_rec = final_state.get("recommended_loan_amount", {})
            rate_rec = final_state.get("recommended_interest_rate", {})
        else:
            decision = final_state.decision or "Review Required"
            risk_score = final_state.risk_score or 50
            risk_level = final_state.risk_level or "Medium"
            confidence = final_state.confidence_level or 0.5
            is_eligible = final_state.is_eligible or False
            key_factors = final_state.key_decision_factors or []
            explanation = final_state.explanation or ""
            conditions = final_state.approval_conditions or []
            loan_rec = final_state.recommended_loan_amount or {}
            rate_rec = final_state.recommended_interest_rate or {}

        # Return structured response
        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "decision": decision,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "confidence_level": round(confidence, 2),
            "confidence_percentage": round(confidence * 100, 1),
            "is_eligible": is_eligible,
            "key_decision_factors": key_factors,
            "explanation": explanation,
            "approval_conditions": conditions,
            "recommended_loan_amount": loan_rec,
            "recommended_interest_rate": rate_rec,
        }

    def get_decision_rationale(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed rationale behind the decision."""
        decision = self.make_lending_decision(applicant_data)

        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "decision": decision["decision"],
            "rationale": {
                "overall_risk_score": decision["risk_score"],
                "eligibility_status": decision["is_eligible"],
                "confidence": decision["confidence_level"],
            },
            "key_factors": decision["key_decision_factors"],
            "approval_conditions": decision["approval_conditions"],
        }
