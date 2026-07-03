"""
Applicant Profile Agent v2 - LangGraph Implementation

Uses Claude Sonnet LLM with LangGraph for intelligent applicant profile analysis.
Evaluates income stability, employment risk, credit history, and application completeness.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from backend.llm_config import get_llm_with_temp, TEMPERATURE_SETTINGS
from backend.agents.state import (
    ApplicantData,
    ApplicantProfileState,
    IncomeStabilityAnalysis,
    EmploymentRiskAnalysis,
    CreditHistoryAnalysis,
    ApplicationCompletenessCheck,
)
from backend.agents.prompts import (
    APPLICANT_PROFILE_AGENT_SYSTEM_PROMPT,
    APPLICANT_PROFILE_INCOME_ANALYSIS_PROMPT,
    APPLICANT_PROFILE_EMPLOYMENT_RISK_PROMPT,
    APPLICANT_PROFILE_CREDIT_ANALYSIS_PROMPT,
)
from utils import get_credit_score_category, calculate_debt_to_income
from config import EMPLOYMENT_WEIGHTS, LOCATION_WEIGHTS, AGE_RISK_FACTORS, ELIGIBILITY_CRITERIA


def validate_applicant_data_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Validate required applicant data fields."""
    data = state.applicant_data
    required_fields = [
        "applicant_id", "age", "monthly_income", "employment_type",
        "credit_score", "location", "loan_amount", "tenure_months", "interest_rate"
    ]

    missing = [f for f in required_fields if not hasattr(data, f) or getattr(data, f) is None]
    if missing:
        state.llm_analysis = f"Missing required fields: {', '.join(missing)}"
        return state

    return state


def analyze_income_stability_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Analyze applicant's income stability using LLM."""
    if not state.applicant_data:
        return state

    data = state.applicant_data
    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = APPLICANT_PROFILE_INCOME_ANALYSIS_PROMPT.format(
        age=data.age,
        monthly_income=f"{data.monthly_income:,.0f}",
        employment_type=data.employment_type,
        loan_amount=f"{data.loan_amount:,.0f}"
    )

    try:
        response = llm.invoke([HumanMessage(content=prompt_text)])
        response_text = response.content

        # Extract JSON from response
        if "```json" in response_text:
            json_str = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            json_str = response_text.split("```")[1].split("```")[0]
        else:
            json_str = response_text

        analysis_dict = json.loads(json_str)
        state.income_stability = IncomeStabilityAnalysis(**analysis_dict)
    except Exception as e:
        state.llm_analysis = f"Income stability analysis error: {str(e)}"

    return state


def evaluate_employment_risk_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Evaluate employment risk using LLM."""
    if not state.applicant_data:
        return state

    data = state.applicant_data
    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = APPLICANT_PROFILE_EMPLOYMENT_RISK_PROMPT.format(
        employment_type=data.employment_type,
        location=data.location,
        age=data.age,
        monthly_income=f"{data.monthly_income:,.0f}"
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

        analysis_dict = json.loads(json_str)
        analysis_dict["employment_type"] = data.employment_type
        analysis_dict["location"] = data.location
        analysis_dict["age"] = data.age
        state.employment_risk = EmploymentRiskAnalysis(**analysis_dict)
    except Exception as e:
        state.llm_analysis = f"Employment risk analysis error: {str(e)}"

    return state


def assess_credit_history_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Assess credit history using LLM."""
    if not state.applicant_data:
        return state

    data = state.applicant_data

    # Calculate DTI for context
    dti = calculate_debt_to_income(
        data.monthly_income,
        data.existing_liabilities,
        data.loan_amount,
        data.tenure_months,
        data.interest_rate
    )
    dti_percentage = dti * 100

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = APPLICANT_PROFILE_CREDIT_ANALYSIS_PROMPT.format(
        credit_score=data.credit_score,
        existing_liabilities=f"{data.existing_liabilities:,.0f}",
        monthly_income=f"{data.monthly_income:,.0f}",
        dti_percentage=f"{dti_percentage:.2f}"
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

        analysis_dict = json.loads(json_str)
        state.credit_history = CreditHistoryAnalysis(**analysis_dict)
    except Exception as e:
        state.llm_analysis = f"Credit history analysis error: {str(e)}"

    return state


def check_application_completeness_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Check application completeness."""
    if not state.applicant_data:
        return state

    data = state.applicant_data

    required_fields = [
        "applicant_id", "age", "monthly_income", "employment_type",
        "credit_score", "location", "loan_amount", "tenure_months", "interest_rate"
    ]

    missing_fields = []
    quality_issues = []
    recommendations = []

    for field in required_fields:
        val = getattr(data, field, None)
        if val is None or (isinstance(val, (int, float)) and val <= 0 and field != "existing_liabilities"):
            missing_fields.append(field)

    # Data quality checks
    if data.credit_score < 300 or data.credit_score > 900:
        quality_issues.append(f"Credit score {data.credit_score} outside normal range")
        recommendations.append("Verify credit score")

    if data.age < 21 or data.age > 75:
        quality_issues.append(f"Age {data.age} may indicate error")
        recommendations.append("Verify applicant age")

    if data.tenure_months < 6 or data.tenure_months > 360:
        quality_issues.append(f"Tenure {data.tenure_months} outside typical range")

    completed_fields = len(required_fields) - len(missing_fields)
    completeness_score = (completed_fields / len(required_fields)) * 100

    if not quality_issues and not missing_fields:
        completeness_score = min(completeness_score + 10, 100)

    state.completeness = ApplicationCompletenessCheck(
        completeness_score=completeness_score,
        is_complete=len(missing_fields) == 0 and len(quality_issues) == 0,
        missing_fields=missing_fields,
        quality_issues=quality_issues,
        recommendations=recommendations if recommendations else ["All checks passed"]
    )

    return state


def summarize_profile_node(state: ApplicantProfileState) -> ApplicantProfileState:
    """Generate comprehensive profile summary."""
    if not all([state.income_stability, state.employment_risk, state.credit_history, state.completeness]):
        state.overall_risk_level = "Analysis Incomplete"
        return state

    # Calculate overall risk score
    income_risk = 100 - state.income_stability.score
    employment_risk_score = state.employment_risk.risk_score

    # Map credit category to risk score
    credit_category_to_risk = {
        "Excellent": 10,
        "Good": 25,
        "Fair": 45,
        "Poor": 70,
    }
    credit_risk = credit_category_to_risk.get(state.credit_history.category, 50)
    completeness_risk = 100 - state.completeness.completeness_score

    overall_risk = (
        income_risk * 0.25 +
        employment_risk_score * 0.30 +
        credit_risk * 0.30 +
        completeness_risk * 0.15
    )

    state.overall_risk_score = round(min(max(overall_risk, 0), 100), 2)

    # Determine risk level
    if state.overall_risk_score < 20:
        state.overall_risk_level = "Minimal"
        state.summary_recommendation = "Very low-risk applicant; recommend approval"
    elif state.overall_risk_score < 35:
        state.overall_risk_level = "Low"
        state.summary_recommendation = "Low-risk applicant; recommend approval"
    elif state.overall_risk_score < 50:
        state.overall_risk_level = "Medium"
        state.summary_recommendation = "Medium-risk applicant; approve with monitoring"
    elif state.overall_risk_score < 70:
        state.overall_risk_level = "High"
        state.summary_recommendation = "High-risk applicant; consider additional security"
    else:
        state.overall_risk_level = "Critical"
        state.summary_recommendation = "Critical-risk applicant; recommend rejection or mitigation"

    return state


def create_applicant_profile_graph():
    """Create LangGraph for applicant profile analysis."""
    graph = StateGraph(ApplicantProfileState)

    # Add nodes
    graph.add_node("validate_data", validate_applicant_data_node)
    graph.add_node("analyze_income", analyze_income_stability_node)
    graph.add_node("evaluate_employment", evaluate_employment_risk_node)
    graph.add_node("assess_credit", assess_credit_history_node)
    graph.add_node("check_completeness", check_application_completeness_node)
    graph.add_node("summarize", summarize_profile_node)

    # Add edges
    graph.add_edge("validate_data", "analyze_income")
    graph.add_edge("analyze_income", "evaluate_employment")
    graph.add_edge("evaluate_employment", "assess_credit")
    graph.add_edge("assess_credit", "check_completeness")
    graph.add_edge("check_completeness", "summarize")
    graph.add_edge("summarize", END)

    graph.set_entry_point("validate_data")

    return graph.compile()


class ApplicantProfileAgentV2:
    """
    Applicant Profile Agent using LangGraph and Claude Sonnet.
    Analyzes applicant profiles through multiple dimensions.
    """

    def __init__(self):
        """Initialize the agent with compiled graph."""
        self.graph = create_applicant_profile_graph()

    def generate_profile_summary(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive applicant profile summary."""
        # Create initial state
        state = ApplicantProfileState(
            applicant_data=ApplicantData(**applicant_data)
        )

        # Run graph
        final_state = self.graph.invoke(state)

        # Handle both dict and state object responses from LangGraph
        if isinstance(final_state, dict):
            final_state_obj = final_state
        else:
            final_state_obj = final_state.dict() if hasattr(final_state, 'dict') else final_state

        # Extract data safely
        income_stability = final_state_obj.get('income_stability', {}) if isinstance(final_state_obj, dict) else (final_state_obj.income_stability.dict() if hasattr(final_state_obj, 'income_stability') and final_state_obj.income_stability else {})
        employment_risk = final_state_obj.get('employment_risk', {}) if isinstance(final_state_obj, dict) else (final_state_obj.employment_risk.dict() if hasattr(final_state_obj, 'employment_risk') and final_state_obj.employment_risk else {})
        credit_history = final_state_obj.get('credit_history', {}) if isinstance(final_state_obj, dict) else (final_state_obj.credit_history.dict() if hasattr(final_state_obj, 'credit_history') and final_state_obj.credit_history else {})
        completeness = final_state_obj.get('completeness', {}) if isinstance(final_state_obj, dict) else (final_state_obj.completeness.dict() if hasattr(final_state_obj, 'completeness') and final_state_obj.completeness else {})
        overall_risk_score = final_state_obj.get('overall_risk_score') if isinstance(final_state_obj, dict) else (getattr(final_state_obj, 'overall_risk_score', 50) if hasattr(final_state_obj, 'overall_risk_score') else 50)
        overall_risk_level = final_state_obj.get('overall_risk_level', 'Unknown') if isinstance(final_state_obj, dict) else (getattr(final_state_obj, 'overall_risk_level', 'Unknown') if hasattr(final_state_obj, 'overall_risk_level') else 'Unknown')
        summary_recommendation = final_state_obj.get('summary_recommendation', '') if isinstance(final_state_obj, dict) else (getattr(final_state_obj, 'summary_recommendation', '') if hasattr(final_state_obj, 'summary_recommendation') else '')

        # Return structured response
        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "income_stability": income_stability,
            "employment_risk": employment_risk,
            "credit_history": credit_history,
            "application_completeness": completeness,
            "overall_risk_score": overall_risk_score,
            "overall_risk_level": overall_risk_level,
            "summary_recommendation": summary_recommendation,
        }
