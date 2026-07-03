"""
LangGraph Workflow Orchestration for Loan Approval System

Implements a sophisticated multi-agent workflow using LangGraph for:
- Explicit state management
- Node-based agent orchestration
- Decision routing
- Conditional branching
- Error handling and fallbacks
"""

from typing import TypedDict, Annotated, Optional
import logging
from datetime import datetime

from langgraph.graph import StateGraph, START, END
from langgraph.types import Command

from backend.agents.applicant_profile_agent import ApplicantProfileAgent
from backend.agents.financial_risk_agent import FinancialRiskAnalysisAgent
from backend.agents.loan_decision_agent import LoanDecisionAgent
from backend.agents.compliance_orchestrator import ComplianceOrchestrator

logger = logging.getLogger(__name__)


# ============================================================================
# STATE DEFINITIONS
# ============================================================================

class ApplicationState(TypedDict):
    """Complete application state flowing through the workflow"""
    # Input
    applicant_id: str
    age: int
    monthly_income: float
    employment_type: str
    credit_score: int
    existing_liabilities: float
    location: str
    loan_amount: float
    tenure_months: int
    interest_rate: float

    # Computed metrics
    monthly_emi: Optional[float]
    dti_ratio: Optional[float]
    lti_ratio: Optional[float]

    # Agent outputs
    profile_analysis: Optional[dict]
    risk_analysis: Optional[dict]
    decision: Optional[dict]
    compliance_action: Optional[dict]

    # Workflow state
    step: str  # Current workflow step
    status: str  # Current status
    error: Optional[str]  # Error message if any
    timestamp: str


# ============================================================================
# AGENT NODES
# ============================================================================

def profile_analysis_node(state: ApplicationState) -> ApplicationState:
    """
    STEP 1: Applicant Profile Analysis

    Analyzes applicant profile across multiple dimensions:
    - Income stability
    - Employment risk
    - Credit history
    - Application completeness

    Output: profile_analysis dict with stability score, risk level, flags
    """
    logger.info(f"Starting profile analysis for {state['applicant_id']}")

    try:
        agent = ApplicantProfileAgent()

        # Analyze income stability
        income_analysis = agent.analyze_income_stability(
            age=state["age"],
            monthly_income=state["monthly_income"],
            employment_type=state["employment_type"],
            loan_amount=state["loan_amount"]
        )

        # Analyze employment risk
        employment_risk = agent.analyze_employment_risk(
            employment_type=state["employment_type"],
            age=state["age"]
        )

        # Analyze credit profile
        credit_analysis = agent.analyze_credit_profile(
            credit_score=state["credit_score"]
        )

        state["profile_analysis"] = {
            "income_stability": income_analysis,
            "employment_risk": employment_risk,
            "credit_analysis": credit_analysis,
            "timestamp": datetime.now().isoformat(),
            "status": "COMPLETE"
        }

        state["step"] = "profile_analysis_complete"
        state["status"] = "PROFILE_ANALYZED"

        logger.info(f"Profile analysis complete for {state['applicant_id']}")
        return state

    except Exception as e:
        logger.error(f"Profile analysis failed: {str(e)}")
        state["error"] = f"Profile analysis error: {str(e)}"
        state["step"] = "profile_analysis_failed"
        state["status"] = "ERROR"
        return state


def risk_analysis_node(state: ApplicationState) -> ApplicationState:
    """
    STEP 2: Financial Risk Analysis

    Comprehensive financial risk assessment:
    - Debt-to-income ratio analysis
    - Loan-to-income ratio analysis
    - Credit score risk level
    - Anomaly detection
    - Combined risk scoring

    Output: risk_analysis dict with risk scores, confidence, recommendation
    """
    logger.info(f"Starting risk analysis for {state['applicant_id']}")

    try:
        agent = FinancialRiskAnalysisAgent()

        # Calculate financial metrics
        from backend.core.financial_calculator import FinancialCalculator
        calc = FinancialCalculator()

        state["monthly_emi"] = calc.calculate_monthly_emi(
            state["loan_amount"],
            state["interest_rate"],
            state["tenure_months"]
        )

        state["dti_ratio"] = calc.calculate_debt_to_income_ratio(
            state["monthly_income"],
            state["existing_liabilities"] / 12,
            state["monthly_emi"]
        )

        state["lti_ratio"] = calc.calculate_loan_to_income_ratio(
            state["loan_amount"],
            state["monthly_income"]
        )

        # Perform risk analysis
        risk_result = agent.generate_risk_analysis_summary({
            "credit_score": state["credit_score"],
            "dti_ratio": state["dti_ratio"],
            "lti_ratio": state["lti_ratio"],
            "monthly_income": state["monthly_income"],
            "loan_amount": state["loan_amount"],
            "employment_type": state["employment_type"]
        })

        state["risk_analysis"] = {
            "metrics": {
                "monthly_emi": state["monthly_emi"],
                "dti_ratio": state["dti_ratio"],
                "lti_ratio": state["lti_ratio"]
            },
            "analysis": risk_result,
            "timestamp": datetime.now().isoformat(),
            "status": "COMPLETE"
        }

        state["step"] = "risk_analysis_complete"
        state["status"] = "RISK_ANALYZED"

        logger.info(f"Risk analysis complete for {state['applicant_id']}")
        return state

    except Exception as e:
        logger.error(f"Risk analysis failed: {str(e)}")
        state["error"] = f"Risk analysis error: {str(e)}"
        state["step"] = "risk_analysis_failed"
        state["status"] = "ERROR"
        return state


def decision_node(state: ApplicationState) -> ApplicationState:
    """
    STEP 3: Loan Decision Making

    Synthesizes profile and risk analysis to make lending decision:
    - Combines analysis from previous agents
    - Calculates overall risk score
    - Determines decision: Approve/Reject/Conditional/Review
    - Identifies key decision factors
    - Provides confidence level

    Output: decision dict with status, score, confidence, explanation
    """
    logger.info(f"Starting decision for {state['applicant_id']}")

    try:
        agent = LoanDecisionAgent()

        # Synthesize decision from analyses
        decision_result = agent.make_lending_decision({
            "profile_analysis": state.get("profile_analysis", {}),
            "risk_analysis": state.get("risk_analysis", {}),
            "credit_score": state["credit_score"],
            "dti_ratio": state["dti_ratio"],
            "lti_ratio": state["lti_ratio"]
        })

        state["decision"] = {
            "status": decision_result.get("decision", "REVIEW_REQUIRED"),
            "score": decision_result.get("risk_score", 50),
            "confidence": decision_result.get("confidence_level", 0.5),
            "explanation": decision_result.get("explanation", ""),
            "key_factors": decision_result.get("key_decision_factors", []),
            "timestamp": datetime.now().isoformat(),
            "status": "COMPLETE"
        }

        state["step"] = "decision_complete"
        state["status"] = f"DECISION_MADE_{decision_result.get('decision', 'UNKNOWN')}"

        logger.info(f"Decision made for {state['applicant_id']}: {state['decision']['status']}")
        return state

    except Exception as e:
        logger.error(f"Decision making failed: {str(e)}")
        state["error"] = f"Decision error: {str(e)}"
        state["step"] = "decision_failed"
        state["status"] = "ERROR"
        return state


def compliance_node(state: ApplicationState) -> ApplicationState:
    """
    STEP 4: Compliance & Action Orchestration

    Handles compliance checks and action determination:
    - Routes decision to appropriate action
    - Sends notifications if needed
    - Logs compliance information
    - Creates case record
    - Determines next steps

    Output: compliance_action dict with action, notifications, case_id
    """
    logger.info(f"Starting compliance check for {state['applicant_id']}")

    try:
        agent = ComplianceOrchestrator()

        # Orchestrate compliance action
        compliance_result = agent.orchestrate_loan_decision({
            "applicant_id": state["applicant_id"],
            "decision": state.get("decision", {}),
            "profile_analysis": state.get("profile_analysis", {}),
            "risk_analysis": state.get("risk_analysis", {})
        })

        state["compliance_action"] = {
            "action": compliance_result.get("action_taken", "PROCESS"),
            "notifications": compliance_result.get("notifications_sent", []),
            "case_id": compliance_result.get("case_id", f"CASE-{state['applicant_id']}"),
            "summary": compliance_result.get("summary", ""),
            "timestamp": datetime.now().isoformat(),
            "status": "COMPLETE"
        }

        state["step"] = "compliance_complete"
        state["status"] = f"COMPLIANCE_CHECKED_{compliance_result.get('action_taken', 'PROCESS')}"

        logger.info(f"Compliance check complete for {state['applicant_id']}")
        return state

    except Exception as e:
        logger.error(f"Compliance check failed: {str(e)}")
        state["error"] = f"Compliance error: {str(e)}"
        state["step"] = "compliance_failed"
        state["status"] = "ERROR"
        return state


# ============================================================================
# CONDITIONAL ROUTING
# ============================================================================

def route_to_decision(state: ApplicationState) -> str:
    """
    Route based on profile analysis results

    Conditions:
    - If profile incomplete/invalid → END (reject)
    - Otherwise → continue to risk analysis
    """
    if state.get("error"):
        logger.warning(f"Routing to END due to error: {state['error']}")
        return "end"

    if state.get("profile_analysis", {}).get("status") == "COMPLETE":
        logger.info("Routing to risk analysis")
        return "risk_analysis"

    logger.warning("Routing to END - profile incomplete")
    return "end"


def route_to_compliance(state: ApplicationState) -> str:
    """
    Route based on decision results

    Conditions:
    - If error occurred → END
    - If decision made → continue to compliance
    """
    if state.get("error"):
        logger.warning(f"Routing to END due to error: {state['error']}")
        return "end"

    if state.get("decision", {}).get("status") in ["COMPLETE"]:
        logger.info("Routing to compliance")
        return "compliance"

    logger.warning("Routing to END - decision not made")
    return "end"


# ============================================================================
# WORKFLOW BUILDER
# ============================================================================

def create_loan_approval_workflow():
    """
    Create and compile the complete LangGraph workflow

    Workflow Structure:
    START
      ↓
    [PROFILE_ANALYSIS] - Analyze applicant profile
      ↓
    (Route decision) → Route to Risk Analysis or End
      ↓
    [RISK_ANALYSIS] - Assess financial risk
      ↓
    [DECISION] - Make loan decision
      ↓
    (Route to compliance) → Route to Compliance or End
      ↓
    [COMPLIANCE] - Check compliance and create actions
      ↓
    END
    """

    # Create workflow graph
    workflow = StateGraph(ApplicationState)

    # Add nodes for each agent
    workflow.add_node("profile_analysis", profile_analysis_node)
    workflow.add_node("risk_analysis", risk_analysis_node)
    workflow.add_node("decision", decision_node)
    workflow.add_node("compliance", compliance_node)

    # Set entry point
    workflow.add_edge(START, "profile_analysis")

    # Add conditional edges (routing logic)
    workflow.add_conditional_edges(
        "profile_analysis",
        route_to_decision,
        {
            "risk_analysis": "risk_analysis",
            "end": END
        }
    )

    # Linear progression: risk_analysis → decision
    workflow.add_edge("risk_analysis", "decision")

    # Conditional routing: decision → compliance or END
    workflow.add_conditional_edges(
        "decision",
        route_to_compliance,
        {
            "compliance": "compliance",
            "end": END
        }
    )

    # Final edge: compliance → END
    workflow.add_edge("compliance", END)

    # Compile workflow
    compiled_workflow = workflow.compile()

    logger.info("LangGraph workflow compiled successfully")
    return compiled_workflow


# ============================================================================
# WORKFLOW EXECUTOR
# ============================================================================

async def execute_loan_approval_workflow(application_data: dict) -> ApplicationState:
    """
    Execute the complete loan approval workflow

    Args:
        application_data: Dictionary with applicant and loan information

    Returns:
        ApplicationState: Final state after workflow completion
    """

    # Initialize state
    initial_state = ApplicationState(
        applicant_id=application_data.get("applicant_id"),
        age=application_data.get("age"),
        monthly_income=application_data.get("monthly_income"),
        employment_type=application_data.get("employment_type"),
        credit_score=application_data.get("credit_score"),
        existing_liabilities=application_data.get("existing_liabilities"),
        location=application_data.get("location"),
        loan_amount=application_data.get("loan_amount"),
        tenure_months=application_data.get("tenure_months"),
        interest_rate=application_data.get("interest_rate"),
        monthly_emi=None,
        dti_ratio=None,
        lti_ratio=None,
        profile_analysis=None,
        risk_analysis=None,
        decision=None,
        compliance_action=None,
        step="START",
        status="INITIATED",
        error=None,
        timestamp=datetime.now().isoformat()
    )

    # Create workflow
    workflow = create_loan_approval_workflow()

    # Execute workflow
    logger.info(f"Executing loan approval workflow for {application_data.get('applicant_id')}")

    try:
        final_state = await workflow.ainvoke(initial_state)
        logger.info(f"Workflow completed for {application_data.get('applicant_id')}")
        return final_state
    except Exception as e:
        logger.error(f"Workflow execution failed: {str(e)}")
        initial_state["error"] = str(e)
        initial_state["status"] = "WORKFLOW_FAILED"
        return initial_state


# ============================================================================
# WORKFLOW DOCUMENTATION
# ============================================================================

WORKFLOW_DOCUMENTATION = """
LANGGRAPH LOAN APPROVAL WORKFLOW
================================

Decision Routing Logic:

1. PROFILE ANALYSIS NODE
   Input: Applicant demographics and basic info
   Output: Income stability, employment risk, credit profile

2. RISK ANALYSIS NODE
   Input: Financial metrics (DTI, LTI)
   Output: Risk scores, financial assessment

3. DECISION NODE
   Input: Combined profile + risk analysis
   Routing:
     - Risk Score < 25  → APPROVE (Excellent profile)
     - Risk Score 25-40 → APPROVE (Good profile)
     - Risk Score 40-55 → CONDITIONAL (Moderate risk)
     - Risk Score 55-70 → REVIEW (High risk, manual review)
     - Risk Score > 70  → REJECT (Critical risk)

   Output: Decision (Approve/Reject/Conditional/Review)

4. COMPLIANCE NODE
   Input: Decision + compliance requirements
   Output: Action, notifications, case record

Conditional Branching:
   Profile Analysis → [Route check] → Risk Analysis OR END
   Decision → [Route check] → Compliance OR END

Error Handling:
   Any node failure: Capture error, update state, route to END

State Management:
   Complete ApplicationState flows through entire workflow
   Each node updates relevant fields
   Final state contains all analysis and decision info
"""


if __name__ == "__main__":
    # Print documentation
    print(WORKFLOW_DOCUMENTATION)
