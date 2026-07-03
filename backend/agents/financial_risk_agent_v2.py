"""
Financial Risk Analysis Agent v2 - LangGraph Implementation

Uses Claude Sonnet LLM with LangGraph for intelligent financial risk analysis.
Evaluates DTI, credit risk, loan amount risk, and anomalies.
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
    FinancialRiskState,
    DTIAnalysisResult,
    CreditRiskResult,
    LoanAmountRiskResult,
    AnomalyDetectionResult,
)
from backend.agents.prompts import (
    FINANCIAL_RISK_AGENT_SYSTEM_PROMPT,
    FINANCIAL_RISK_DTI_ASSESSMENT_PROMPT,
    FINANCIAL_RISK_CREDIT_ASSESSMENT_PROMPT,
    FINANCIAL_RISK_LOAN_AMOUNT_ASSESSMENT_PROMPT,
    FINANCIAL_RISK_ANOMALY_DETECTION_PROMPT,
)
from utils import (
    calculate_emi,
    calculate_debt_to_income,
    calculate_loan_to_income,
    get_credit_score_category,
)
from config import EMPLOYMENT_WEIGHTS, LOCATION_WEIGHTS, AGE_RISK_FACTORS, ELIGIBILITY_CRITERIA


def analyze_dti_node(state: FinancialRiskState) -> FinancialRiskState:
    """Analyze Debt-to-Income ratio."""
    if not state.applicant_data:
        return state

    data = state.applicant_data

    # Calculate DTI using utility function
    dti_ratio = calculate_debt_to_income(
        data.monthly_income,
        data.existing_liabilities,
        data.loan_amount,
        data.tenure_months,
        data.interest_rate,
    )
    dti_percentage = dti_ratio * 100

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = FINANCIAL_RISK_DTI_ASSESSMENT_PROMPT.format(
        monthly_income=f"{data.monthly_income:,.0f}",
        existing_liabilities=f"{data.existing_liabilities:,.0f}",
        loan_amount=f"{data.loan_amount:,.0f}",
        tenure_months=data.tenure_months,
        interest_rate=data.interest_rate,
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
        analysis_dict["dti_ratio"] = round(dti_ratio, 4)
        analysis_dict["dti_percentage"] = round(dti_percentage, 2)
        analysis_dict["factors"] = {
            "monthly_income": data.monthly_income,
            "existing_liabilities": data.existing_liabilities,
            "new_loan_emi": calculate_emi(data.loan_amount, data.interest_rate, data.tenure_months),
            "disposable_income": data.monthly_income - (
                calculate_emi(data.existing_liabilities, 8.5, 60) +
                calculate_emi(data.loan_amount, data.interest_rate, data.tenure_months)
            )
        }
        state.dti_analysis = DTIAnalysisResult(**analysis_dict)
    except Exception as e:
        state.llm_reasoning = f"DTI analysis error: {str(e)}"

    return state


def assess_credit_risk_node(state: FinancialRiskState) -> FinancialRiskState:
    """Assess credit score risk."""
    if not state.applicant_data:
        return state

    data = state.applicant_data
    category = get_credit_score_category(data.credit_score)

    # Get DTI for context
    dti_percentage = 0.0
    if state.dti_analysis:
        dti_percentage = state.dti_analysis.dti_percentage

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = FINANCIAL_RISK_CREDIT_ASSESSMENT_PROMPT.format(
        credit_score=data.credit_score,
        category=category,
        dti_percentage=f"{dti_percentage:.2f}",
        existing_liabilities=f"{data.existing_liabilities:,.0f}"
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
        analysis_dict["credit_score"] = data.credit_score
        analysis_dict["factors"] = {
            "credit_trend": "Stable" if dti_percentage < 45 else "Declining",
            "historical_default_probability": analysis_dict.get("default_probability", 15)
        }
        state.credit_risk = CreditRiskResult(**analysis_dict)
    except Exception as e:
        state.llm_reasoning = f"Credit risk assessment error: {str(e)}"

    return state


def analyze_loan_amount_risk_node(state: FinancialRiskState) -> FinancialRiskState:
    """Analyze loan amount risk."""
    if not state.applicant_data:
        return state

    data = state.applicant_data
    annual_income = data.monthly_income * 12
    lti_ratio = calculate_loan_to_income(data.loan_amount, annual_income)
    lti_percentage = lti_ratio * 100

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = FINANCIAL_RISK_LOAN_AMOUNT_ASSESSMENT_PROMPT.format(
        loan_amount=f"{data.loan_amount:,.0f}",
        annual_income=f"{annual_income:,.0f}",
        lti_percentage=f"{lti_percentage:.2f}",
        employment_type=data.employment_type,
        location=data.location,
        age=data.age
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
        analysis_dict["loan_amount"] = data.loan_amount
        analysis_dict["lti_ratio"] = round(lti_ratio, 4)
        analysis_dict["lti_percentage"] = round(lti_percentage, 2)
        analysis_dict["factors"] = {
            "annual_income": annual_income,
            "sustainability_factor": 1.0 if lti_percentage <= 500 else 0.5
        }
        state.loan_amount_risk = LoanAmountRiskResult(**analysis_dict)
    except Exception as e:
        state.llm_reasoning = f"Loan amount risk analysis error: {str(e)}"

    return state


def detect_anomalies_node(state: FinancialRiskState) -> FinancialRiskState:
    """Detect anomalies in applicant profile."""
    if not state.applicant_data:
        return state

    data = state.applicant_data
    annual_income = data.monthly_income * 12
    lti_percentage = (data.loan_amount / annual_income * 100) if annual_income > 0 else 0

    llm = get_llm_with_temp(TEMPERATURE_SETTINGS["analysis"])

    prompt_text = FINANCIAL_RISK_ANOMALY_DETECTION_PROMPT.format(
        age=data.age,
        monthly_income=f"{data.monthly_income:,.0f}",
        credit_score=data.credit_score,
        loan_amount=f"{data.loan_amount:,.0f}",
        lti_percentage=f"{lti_percentage:.2f}",
        tenure_months=data.tenure_months,
        employment_type=data.employment_type,
        location=data.location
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
        state.anomaly_detection = AnomalyDetectionResult(**analysis_dict)
    except Exception as e:
        state.llm_reasoning = f"Anomaly detection error: {str(e)}"

    return state


def synthesize_risk_node(state: FinancialRiskState) -> FinancialRiskState:
    """Synthesize all risk analyses into combined score."""
    if not all([state.dti_analysis, state.credit_risk, state.loan_amount_risk, state.anomaly_detection]):
        state.overall_risk_level = "Analysis Incomplete"
        return state

    # Weighted combination
    dti_weight = 0.35
    credit_weight = 0.30
    loan_weight = 0.25
    anomaly_weight = 0.10

    combined_score = (
        state.dti_analysis.risk_score * dti_weight +
        state.credit_risk.risk_score * credit_weight +
        state.loan_amount_risk.risk_score * loan_weight +
        state.anomaly_detection.anomaly_risk_score * anomaly_weight
    )

    state.combined_financial_risk_score = round(combined_score, 2)

    # Determine overall risk level
    if combined_score < 20:
        state.overall_risk_level = "Minimal"
        state.recommendation = "✅ APPROVE - Very low financial risk"
    elif combined_score < 35:
        state.overall_risk_level = "Low"
        state.recommendation = "✅ APPROVE - Low financial risk; favorable terms"
    elif combined_score < 50:
        state.overall_risk_level = "Medium"
        state.recommendation = "⚠️ CONDITIONAL - Moderate risk; standard terms with monitoring"
    elif combined_score < 70:
        state.overall_risk_level = "High"
        state.recommendation = "❌ REVIEW - High financial risk; enhanced security needed"
    else:
        state.overall_risk_level = "Critical"
        state.recommendation = "🛑 REJECT - Critical financial risk"

    return state


def create_financial_risk_graph():
    """Create LangGraph for financial risk analysis."""
    graph = StateGraph(FinancialRiskState)

    # Add nodes
    graph.add_node("analyze_dti", analyze_dti_node)
    graph.add_node("assess_credit", assess_credit_risk_node)
    graph.add_node("analyze_loan_amount", analyze_loan_amount_risk_node)
    graph.add_node("detect_anomalies", detect_anomalies_node)
    graph.add_node("synthesize", synthesize_risk_node)

    # Add edges
    graph.add_edge("analyze_dti", "assess_credit")
    graph.add_edge("assess_credit", "analyze_loan_amount")
    graph.add_edge("analyze_loan_amount", "detect_anomalies")
    graph.add_edge("detect_anomalies", "synthesize")
    graph.add_edge("synthesize", END)

    graph.set_entry_point("analyze_dti")

    return graph.compile()


class FinancialRiskAnalysisAgentV2:
    """
    Financial Risk Analysis Agent using LangGraph and Claude Sonnet.
    Comprehensive financial risk assessment.
    """

    def __init__(self):
        """Initialize the agent with compiled graph."""
        self.graph = create_financial_risk_graph()

    def generate_risk_analysis_summary(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive financial risk analysis."""
        # Create initial state
        state = FinancialRiskState(
            applicant_data=ApplicantData(**applicant_data)
        )

        # Run graph
        final_state = self.graph.invoke(state)

        # Handle both dict and state object responses
        if isinstance(final_state, dict):
            final_state_obj = final_state
        else:
            final_state_obj = final_state

        # Extract data safely using getattr
        dti = getattr(final_state_obj, 'dti_analysis', None) or (final_state_obj.get('dti_analysis', {}) if isinstance(final_state_obj, dict) else {})
        dti_dict = dti.dict() if hasattr(dti, 'dict') else (dti if isinstance(dti, dict) else {})

        credit = getattr(final_state_obj, 'credit_risk', None) or (final_state_obj.get('credit_risk', {}) if isinstance(final_state_obj, dict) else {})
        credit_dict = credit.dict() if hasattr(credit, 'dict') else (credit if isinstance(credit, dict) else {})

        loan = getattr(final_state_obj, 'loan_amount_risk', None) or (final_state_obj.get('loan_amount_risk', {}) if isinstance(final_state_obj, dict) else {})
        loan_dict = loan.dict() if hasattr(loan, 'dict') else (loan if isinstance(loan, dict) else {})

        anomaly = getattr(final_state_obj, 'anomaly_detection', None) or (final_state_obj.get('anomaly_detection', {}) if isinstance(final_state_obj, dict) else {})
        anomaly_dict = anomaly.dict() if hasattr(anomaly, 'dict') else (anomaly if isinstance(anomaly, dict) else {})

        # Return structured response
        return {
            "applicant_id": applicant_data.get("applicant_id", "UNKNOWN"),
            "dti_analysis": dti_dict,
            "credit_score_risk": credit_dict,
            "loan_amount_risk": loan_dict,
            "anomaly_detection": anomaly_dict,
            "combined_financial_risk_score": getattr(final_state_obj, 'combined_financial_risk_score', 50) or final_state_obj.get('combined_financial_risk_score', 50) if isinstance(final_state_obj, dict) else 50,
            "overall_risk_level": getattr(final_state_obj, 'overall_risk_level', 'Unknown') or final_state_obj.get('overall_risk_level', 'Unknown') if isinstance(final_state_obj, dict) else 'Unknown',
            "reasoning": getattr(final_state_obj, 'llm_reasoning', '') or final_state_obj.get('llm_reasoning', '') if isinstance(final_state_obj, dict) else '',
            "recommendation": getattr(final_state_obj, 'recommendation', '') or final_state_obj.get('recommendation', '') if isinstance(final_state_obj, dict) else '',
        }
