"""
Compliance & Action Orchestrator Agent v2 - LangGraph Implementation

Uses Claude Sonnet LLM with LangGraph to orchestrate loan approval workflow,
manage notifications, compliance logging, and case tracking.
"""

import json
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional
from datetime import datetime
from enum import Enum

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, END
from backend.llm_config import get_llm_with_temp, TEMPERATURE_SETTINGS
from backend.agents.state import (
    ApplicantData,
    ComplianceOrchestratorState,
    LoanDecisionState,
    ActionResult,
    NotificationMessage,
    ComplianceLogEntry,
)
from backend.agents.loan_decision_agent_v2 import LoanDecisionAgentV2
from backend.agents.prompts import (
    COMPLIANCE_ORCHESTRATOR_SYSTEM_PROMPT,
    COMPLIANCE_ACTION_DETERMINATION_PROMPT,
    COMPLIANCE_NOTIFICATION_GENERATION_PROMPT,
)
from config import ELIGIBILITY_CRITERIA


class ActionType(str, Enum):
    """Type of action to execute"""
    APPROVED = "Approved"
    CONDITIONAL_APPROVAL = "Conditional Approval"
    UNDER_REVIEW = "Under Review"
    REJECTED = "Rejected"
    ESCALATED = "Escalated"


class NotificationType(str, Enum):
    """Type of notification to send"""
    APPROVAL = "Approval"
    CONDITIONAL = "Conditional Approval"
    REJECTION = "Rejection"
    UNDER_REVIEW = "Under Review"
    ACTION_REQUIRED = "Action Required"
    COMPLIANCE_ALERT = "Compliance Alert"


def orchestrate_loan_decision_node(state: ComplianceOrchestratorState) -> ComplianceOrchestratorState:
    """Orchestrate the loan decision process."""
    if not state.applicant_data:
        return state

    try:
        # Get lending decision
        decision_agent = LoanDecisionAgentV2()
        decision_dict = decision_agent.make_lending_decision(state.applicant_data.dict())

        # Convert to state object
        state.decision_state = LoanDecisionState(
            applicant_data=state.applicant_data,
            decision=decision_dict.get("decision", "Review Required"),
            risk_score=decision_dict.get("risk_score", 0),
            risk_level=decision_dict.get("risk_level", ""),
            confidence_level=decision_dict.get("confidence_level", 0),
            confidence_percentage=decision_dict.get("confidence_percentage", 0),
            is_eligible=decision_dict.get("is_eligible", False),
            key_decision_factors=decision_dict.get("key_decision_factors", []),
            explanation=decision_dict.get("explanation", ""),
            approval_conditions=decision_dict.get("approval_conditions", []),
            recommended_loan_amount=decision_dict.get("recommended_loan_amount", {}),
            recommended_interest_rate=decision_dict.get("recommended_interest_rate", {}),
        )

        state.case_id = _generate_case_id()
    except Exception as e:
        state.summary = f"Error during decision orchestration: {str(e)}"

    return state


def determine_action_node(state: ComplianceOrchestratorState) -> ComplianceOrchestratorState:
    """Determine action to execute based on decision."""
    if not state.decision_state:
        return state

    decision_text = state.decision_state.decision

    if decision_text == "Approved":
        state.action_taken = ActionType.APPROVED.value
    elif decision_text == "Conditional Approval":
        state.action_taken = ActionType.CONDITIONAL_APPROVAL.value
    elif decision_text == "Review Required":
        state.action_taken = ActionType.UNDER_REVIEW.value
    else:
        state.action_taken = ActionType.REJECTED.value

    # Execute the action
    state.action_result = _execute_action(
        state.action_taken,
        state.applicant_data,
        state.decision_state,
        state.case_id
    )

    return state


def prepare_notifications_node(state: ComplianceOrchestratorState) -> ComplianceOrchestratorState:
    """Prepare notifications to send."""
    if not state.decision_state or not state.action_result:
        return state

    notifications = _prepare_notifications(
        state.action_taken,
        state.applicant_data,
        state.decision_state,
        state.action_result
    )

    state.notifications = [
        NotificationMessage(
            notification_type=n.get("type", ""),
            recipient=n.get("recipient", ""),
            channel=n.get("channel", ""),
            subject=n.get("subject", ""),
            message=n.get("message", ""),
            details=n.get("details")
        )
        for n in notifications
    ]

    return state


def compliance_logging_node(state: ComplianceOrchestratorState) -> ComplianceOrchestratorState:
    """Create compliance log entry."""
    if not state.decision_state:
        return state

    timestamp = datetime.now().isoformat()

    state.compliance_log = ComplianceLogEntry(
        case_id=state.case_id,
        timestamp=timestamp,
        applicant_id=state.applicant_data.applicant_id,
        decision=state.decision_state.decision,
        risk_score=state.decision_state.risk_score,
        action_taken=state.action_taken,
        key_factors=[f.get("factor", "") for f in state.decision_state.key_decision_factors],
        status="Logged"
    )

    state.timestamp = timestamp

    return state


def generate_summary_node(state: ComplianceOrchestratorState) -> ComplianceOrchestratorState:
    """Generate human-readable summary."""
    if not state.decision_state:
        state.summary = "No decision generated"
        return state

    summary_parts = [
        f"Action: {state.action_taken}",
        f"Risk Score: {state.decision_state.risk_score}/100",
        f"Confidence: {state.decision_state.confidence_percentage:.1f}%",
        f"Notifications Sent: {len(state.notifications)}",
    ]

    if state.action_result and state.action_result.detail:
        summary_parts.insert(1, f"Detail: {state.action_result.detail}")

    state.summary = " | ".join(summary_parts)

    return state


def create_compliance_orchestrator_graph():
    """Create LangGraph for compliance orchestration."""
    graph = StateGraph(ComplianceOrchestratorState)

    # Add nodes
    graph.add_node("orchestrate_decision", orchestrate_loan_decision_node)
    graph.add_node("determine_action", determine_action_node)
    graph.add_node("prepare_notifications", prepare_notifications_node)
    graph.add_node("compliance_logging", compliance_logging_node)
    graph.add_node("generate_summary", generate_summary_node)

    # Add edges
    graph.add_edge("orchestrate_decision", "determine_action")
    graph.add_edge("determine_action", "prepare_notifications")
    graph.add_edge("prepare_notifications", "compliance_logging")
    graph.add_edge("compliance_logging", "generate_summary")
    graph.add_edge("generate_summary", END)

    graph.set_entry_point("orchestrate_decision")

    return graph.compile()


# ============================================================================
# Helper Functions
# ============================================================================

def _generate_case_id() -> str:
    """Generate unique case ID."""
    return f"CASE-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"


def _execute_action(
    action: str,
    applicant_data: ApplicantData,
    decision: LoanDecisionState,
    case_id: str,
) -> ActionResult:
    """Execute the action (approval, rejection, etc.)."""
    action_result = ActionResult(
        action=action,
        case_id=case_id,
        applicant_id=applicant_data.applicant_id,
        status="Executed",
        timestamp=datetime.now().isoformat(),
    )

    if action == ActionType.APPROVED.value:
        action_result.detail = "Loan approved"

    elif action == ActionType.CONDITIONAL_APPROVAL.value:
        conditions = decision.approval_conditions or []
        action_result.detail = f"Loan approved with {len(conditions)} condition(s)"

    elif action == ActionType.UNDER_REVIEW.value:
        action_result.detail = "Application sent for manual review"

    else:  # REJECTED
        action_result.detail = "Loan application rejected"

    return action_result


def _prepare_notifications(
    action: str,
    applicant_data: ApplicantData,
    decision: LoanDecisionState,
    action_result: ActionResult,
) -> List[Dict[str, Any]]:
    """Prepare notifications to send."""
    notifications = []

    # Notification to applicant
    if action == ActionType.APPROVED.value:
        notifications.append({
            "type": NotificationType.APPROVAL.value,
            "recipient": applicant_data.applicant_id,
            "channel": "Email",
            "subject": "Your Loan Application Has Been Approved",
            "message": f"Congratulations! Your loan application for ₹{applicant_data.loan_amount:,} has been approved.",
            "details": {
                "loan_amount": applicant_data.loan_amount,
                "interest_rate": decision.recommended_interest_rate.get("recommended_rate"),
                "tenure": applicant_data.tenure_months,
            }
        })

        notifications.append({
            "type": "Internal",
            "recipient": "Loan Department",
            "channel": "Internal System",
            "subject": f"Approved Loan: {applicant_data.applicant_id}",
            "message": f"Loan approved. Ready for disbursement.",
        })

    elif action == ActionType.CONDITIONAL_APPROVAL.value:
        conditions = decision.approval_conditions or []
        notifications.append({
            "type": NotificationType.CONDITIONAL.value,
            "recipient": applicant_data.applicant_id,
            "channel": "Email",
            "subject": "Your Loan Application - Conditional Approval",
            "message": "Your application is approved with conditions. Please review and confirm.",
            "details": {"conditions": [c.get("condition") for c in conditions if isinstance(c, dict)]}
        })

        notifications.append({
            "type": NotificationType.ACTION_REQUIRED.value,
            "recipient": "Loan Verification Team",
            "channel": "Internal System",
            "subject": f"Verification Required: {applicant_data.applicant_id}",
            "message": f"Please verify {len(conditions)} condition(s).",
        })

    elif action == ActionType.UNDER_REVIEW.value:
        notifications.append({
            "type": NotificationType.UNDER_REVIEW.value,
            "recipient": applicant_data.applicant_id,
            "channel": "Email",
            "subject": "Your Loan Application - Under Review",
            "message": "Your application is being reviewed by our team. We will contact you soon.",
        })

        notifications.append({
            "type": NotificationType.ACTION_REQUIRED.value,
            "recipient": "Loan Review Team",
            "channel": "Internal System",
            "subject": f"Escalated for Review: {applicant_data.applicant_id}",
            "message": f"Application risk score: {decision.risk_score}. Requires manual review.",
        })

    else:  # REJECTED
        notifications.append({
            "type": NotificationType.REJECTION.value,
            "recipient": applicant_data.applicant_id,
            "channel": "Email",
            "subject": "Your Loan Application Decision",
            "message": f"Unfortunately, your application for ₹{applicant_data.loan_amount:,} could not be approved.",
            "details": {"reason": "Does not meet lending criteria"}
        })

        if decision.risk_score > 70:
            notifications.append({
                "type": NotificationType.COMPLIANCE_ALERT.value,
                "recipient": "Compliance Officer",
                "channel": "Internal System",
                "subject": f"Rejected - High Risk: {applicant_data.applicant_id}",
                "message": f"Critical risk score: {decision.risk_score}. Logged for compliance review.",
                "details": {"risk_level": "Critical"}
            })

    return notifications


class ComplianceOrchestratorV2:
    """
    Compliance Orchestrator using LangGraph and Claude Sonnet.
    Manages complete loan approval workflow and compliance.
    """

    def __init__(self):
        """Initialize the orchestrator with compiled graph."""
        self.graph = create_compliance_orchestrator_graph()
        self.case_registry = {}

    def orchestrate_loan_decision(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Complete orchestration: decision → action → notification → compliance."""
        # Create initial state
        state = ComplianceOrchestratorState(
            applicant_data=ApplicantData(**applicant_data)
        )

        # Run graph
        final_state = self.graph.invoke(state)

        # Handle both dict and state object responses
        if isinstance(final_state, dict):
            case_id = final_state.get("case_id", f"CASE-{applicant_data.get('applicant_id')}")
            action_taken = final_state.get("action_taken", "Review")
            notifications = final_state.get("notifications_sent", [])
            timestamp = final_state.get("timestamp", "")
            summary = final_state.get("summary", "")
            decision = final_state.get("decision", "Review Required")
        else:
            case_id = getattr(final_state, 'case_id', f"CASE-{applicant_data.get('applicant_id')}")
            action_taken = getattr(final_state, 'action_taken', "Review")
            notifications = [n.dict() if hasattr(n, 'dict') else n for n in getattr(final_state, 'notifications', [])]
            timestamp = getattr(final_state, 'timestamp', "")
            summary = getattr(final_state, 'summary', "")
            decision_state = getattr(final_state, 'decision_state', None)
            decision = decision_state.decision if decision_state and hasattr(decision_state, 'decision') else "Review Required"

        # Store in registry
        self.case_registry[case_id] = {
            "applicant_id": applicant_data.get("applicant_id"),
            "decision": decision,
            "action": action_taken,
            "notifications": len(notifications),
            "timestamp": timestamp,
        }

        # Return result
        return {
            "case_id": case_id,
            "action_taken": action_taken,
            "notifications_sent": notifications,
            "compliance_logged": True,
            "timestamp": timestamp,
            "summary": summary,
        }

    def get_case_status(self, case_id: str) -> Dict[str, Any]:
        """Get status of a specific case."""
        if case_id not in self.case_registry:
            return {"error": f"Case {case_id} not found"}

        case = self.case_registry[case_id]
        return {
            "case_id": case_id,
            "applicant_id": case["applicant_id"],
            "decision": case["decision"],
            "action": case["action"],
            "notifications_sent": case["notifications"],
            "timestamp": case["timestamp"],
        }

    def list_cases(self, limit: int = 10) -> Dict[str, Any]:
        """List recent cases."""
        cases = list(self.case_registry.values())
        cases = cases[-limit:]  # Get last N cases

        return {
            "total_cases": len(self.case_registry),
            "limit": limit,
            "cases": cases,
        }
