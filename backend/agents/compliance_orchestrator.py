"""
Compliance & Action Orchestrator Agent for loan approval workflow execution.

Orchestrates actions based on lending decisions and manages notifications,
compliance logging, case tracking, and action execution.

Integrates all previous agents to provide complete end-to-end workflow:
1. Get applicant data
2. Profile analysis
3. Financial risk analysis
4. Lending decision
5. Execute action (approve/reject/review)
6. Send notifications
7. Log for compliance
8. Track case
"""

import sys
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from backend.agents.loan_decision_agent import LoanDecisionAgent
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


class ComplianceOrchestrator:
    """
    Orchestrator for loan approval workflow execution and compliance.
    Manages actions, notifications, and compliance logging.
    """

    def __init__(self):
        """Initialize the orchestrator with decision agent"""
        self.decision_agent = LoanDecisionAgent()
        self.case_registry = {}  # In-memory case tracking

    def orchestrate_loan_decision(
        self,
        applicant_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Complete orchestration: decision → action → notification → compliance.

        Args:
            applicant_data: Complete applicant information

        Returns:
            Dict with action taken, notification sent, case ID, and summary
        """
        # Generate unique case ID
        case_id = self._generate_case_id()

        # Get lending decision from decision agent
        decision = self.decision_agent.make_lending_decision(applicant_data)

        # Determine action to take
        action = self._determine_action(decision)

        # Execute action
        action_result = self._execute_action(
            action, applicant_data, decision, case_id
        )

        # Prepare notifications
        notifications = self._prepare_notifications(
            action, applicant_data, decision, action_result
        )

        # Log compliance information
        compliance_log = self._create_compliance_log(
            case_id, applicant_data, decision, action, notifications
        )

        # Generate summary
        summary = self._generate_summary(
            decision, action, notifications, action_result
        )

        # Store case in registry
        self.case_registry[case_id] = {
            "applicant_id": applicant_data.get("applicant_id"),
            "decision": decision,
            "action": action,
            "notifications": notifications,
            "compliance_log": compliance_log,
            "timestamp": datetime.now().isoformat(),
        }

        return {
            "case_id": case_id,
            "action_taken": action,
            "notifications_sent": notifications,
            "compliance_logged": True,
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "action_result": action_result,
            "decision_details": decision,
        }

    def get_case_status(self, case_id: str) -> Dict[str, Any]:
        """Get status of a specific case."""
        if case_id not in self.case_registry:
            return {
                "error": f"Case {case_id} not found",
                "case_id": case_id,
            }

        case = self.case_registry[case_id]
        return {
            "case_id": case_id,
            "applicant_id": case["applicant_id"],
            "decision": case["decision"]["decision"],
            "action": case["action"],
            "notifications_sent": len(case["notifications"]),
            "timestamp": case["timestamp"],
            "compliance_status": "Logged",
        }

    def list_cases(
        self,
        limit: int = 10,
        action_filter: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List recent cases with optional filtering."""
        cases = list(self.case_registry.values())

        # Apply filter if provided
        if action_filter:
            cases = [c for c in cases if c["action"] == action_filter]

        # Sort by timestamp (newest first)
        cases.sort(key=lambda c: c["timestamp"], reverse=True)

        # Apply limit
        cases = cases[:limit]

        return {
            "total_cases": len(self.case_registry),
            "filtered_cases": len(cases),
            "limit": limit,
            "cases": [
                {
                    "case_id": list(self.case_registry.keys())[
                        list(self.case_registry.values()).index(c)
                    ],
                    "applicant_id": c["applicant_id"],
                    "decision": c["decision"]["decision"],
                    "action": c["action"],
                    "timestamp": c["timestamp"],
                }
                for c in cases
            ],
        }

    def get_compliance_report(
        self,
        case_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get compliance report for specific case or all cases."""
        if case_id:
            if case_id not in self.case_registry:
                return {"error": f"Case {case_id} not found"}

            case = self.case_registry[case_id]
            return {
                "case_id": case_id,
                "compliance_log": case["compliance_log"],
            }

        # Generate report for all cases
        total_cases = len(self.case_registry)
        approved = sum(
            1
            for c in self.case_registry.values()
            if c["action"] == ActionType.APPROVED.value
        )
        rejected = sum(
            1
            for c in self.case_registry.values()
            if c["action"] == ActionType.REJECTED.value
        )
        conditional = sum(
            1
            for c in self.case_registry.values()
            if c["action"] == ActionType.CONDITIONAL_APPROVAL.value
        )
        review = sum(
            1
            for c in self.case_registry.values()
            if c["action"] == ActionType.UNDER_REVIEW.value
        )

        return {
            "total_cases_processed": total_cases,
            "actions_summary": {
                "approved": approved,
                "approved_percentage": round((approved / total_cases * 100), 1)
                if total_cases > 0
                else 0,
                "conditional": conditional,
                "under_review": review,
                "rejected": rejected,
                "rejected_percentage": round((rejected / total_cases * 100), 1)
                if total_cases > 0
                else 0,
            },
            "timestamp": datetime.now().isoformat(),
        }

    # ============================================================================
    # Private Helper Methods
    # ============================================================================

    def _generate_case_id(self) -> str:
        """Generate unique case ID."""
        return f"CASE-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"

    def _determine_action(self, decision: Dict[str, Any]) -> str:
        """Determine action to execute based on decision."""
        decision_text = decision["decision"]

        if decision_text == "Approved":
            return ActionType.APPROVED.value
        elif decision_text == "Conditional Approval":
            return ActionType.CONDITIONAL_APPROVAL.value
        elif decision_text == "Review Required":
            return ActionType.UNDER_REVIEW.value
        else:
            return ActionType.REJECTED.value

    def _execute_action(
        self,
        action: str,
        applicant_data: Dict[str, Any],
        decision: Dict[str, Any],
        case_id: str,
    ) -> Dict[str, Any]:
        """Execute the action (approval, rejection, etc.)."""
        action_result = {
            "action": action,
            "case_id": case_id,
            "applicant_id": applicant_data.get("applicant_id"),
            "status": "Executed",
            "timestamp": datetime.now().isoformat(),
        }

        if action == ActionType.APPROVED.value:
            action_result.update(
                {
                    "detail": "Loan approved",
                    "loan_amount": applicant_data.get("loan_amount"),
                    "interest_rate": decision.get(
                        "recommended_interest_rate", {}
                    ).get("recommended_rate", applicant_data.get("interest_rate")),
                    "tenure": applicant_data.get("tenure_months"),
                    "next_step": "Disburse funds",
                }
            )

        elif action == ActionType.CONDITIONAL_APPROVAL.value:
            conditions = decision.get("approval_conditions", [])
            action_result.update(
                {
                    "detail": "Loan approved with conditions",
                    "conditions_count": len(conditions),
                    "conditions": conditions,
                    "next_step": "Verify conditions and disburse",
                }
            )

        elif action == ActionType.UNDER_REVIEW.value:
            action_result.update(
                {
                    "detail": "Application sent for manual review",
                    "risk_score": decision.get("risk_score"),
                    "next_step": "Assign to reviewer",
                    "escalation_reason": "Medium to high risk profile",
                }
            )

        else:  # REJECTED
            action_result.update(
                {
                    "detail": "Loan application rejected",
                    "risk_score": decision.get("risk_score"),
                    "reason": "Does not meet lending criteria",
                    "next_step": "Send rejection notice",
                }
            )

        return action_result

    def _prepare_notifications(
        self,
        action: str,
        applicant_data: Dict[str, Any],
        decision: Dict[str, Any],
        action_result: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Prepare notifications to send."""
        notifications = []

        # Notification to applicant
        if action == ActionType.APPROVED.value:
            notifications.append(
                {
                    "type": NotificationType.APPROVAL.value,
                    "recipient": applicant_data.get("applicant_id"),
                    "channel": "Email",
                    "subject": "Your Loan Application Has Been Approved",
                    "message": f"Congratulations! Your loan application for ₹{applicant_data.get('loan_amount'):,} has been approved.",
                    "details": {
                        "loan_amount": applicant_data.get("loan_amount"),
                        "interest_rate": action_result.get("interest_rate"),
                        "tenure": applicant_data.get("tenure_months"),
                        "emi": self._calculate_emi(
                            applicant_data.get("loan_amount"),
                            action_result.get("interest_rate", 8.5),
                            applicant_data.get("tenure_months"),
                        ),
                    },
                }
            )

            # Internal notification
            notifications.append(
                {
                    "type": "Internal",
                    "recipient": "Loan Department",
                    "channel": "Internal System",
                    "subject": f"Approved Loan: {applicant_data.get('applicant_id')}",
                    "message": f"Loan approved for {applicant_data.get('applicant_id')}. Ready for disbursement.",
                }
            )

        elif action == ActionType.CONDITIONAL_APPROVAL.value:
            conditions = decision.get("approval_conditions", [])
            notifications.append(
                {
                    "type": NotificationType.CONDITIONAL.value,
                    "recipient": applicant_data.get("applicant_id"),
                    "channel": "Email",
                    "subject": "Your Loan Application - Conditional Approval",
                    "message": f"Your application is approved with conditions. Please review and confirm.",
                    "conditions": [c.get("condition") for c in conditions],
                }
            )

            notifications.append(
                {
                    "type": NotificationType.ACTION_REQUIRED.value,
                    "recipient": "Loan Verification Team",
                    "channel": "Internal System",
                    "subject": f"Verification Required: {applicant_data.get('applicant_id')}",
                    "message": f"Please verify {len(conditions)} condition(s) for conditional approval.",
                }
            )

        elif action == ActionType.UNDER_REVIEW.value:
            notifications.append(
                {
                    "type": NotificationType.UNDER_REVIEW.value,
                    "recipient": applicant_data.get("applicant_id"),
                    "channel": "Email",
                    "subject": "Your Loan Application - Under Review",
                    "message": "Your application is being reviewed by our team. We will contact you soon.",
                }
            )

            notifications.append(
                {
                    "type": NotificationType.ACTION_REQUIRED.value,
                    "recipient": "Loan Review Team",
                    "channel": "Internal System",
                    "subject": f"Escalated for Review: {applicant_data.get('applicant_id')}",
                    "message": f"Application risk score: {decision.get('risk_score')}. Requires manual review.",
                }
            )

        else:  # REJECTED
            notifications.append(
                {
                    "type": NotificationType.REJECTION.value,
                    "recipient": applicant_data.get("applicant_id"),
                    "channel": "Email",
                    "subject": "Your Loan Application Decision",
                    "message": f"Unfortunately, your application for ₹{applicant_data.get('loan_amount'):,} could not be approved at this time.",
                    "reason": "Does not meet lending criteria",
                }
            )

            # Compliance notification
            if decision.get("risk_score", 0) > 70:
                notifications.append(
                    {
                        "type": NotificationType.COMPLIANCE_ALERT.value,
                        "recipient": "Compliance Officer",
                        "channel": "Internal System",
                        "subject": f"Rejected - High Risk: {applicant_data.get('applicant_id')}",
                        "message": f"Critical risk score: {decision.get('risk_score')}. Logged for compliance review.",
                        "risk_level": "Critical",
                    }
                )

        return notifications

    def _create_compliance_log(
        self,
        case_id: str,
        applicant_data: Dict[str, Any],
        decision: Dict[str, Any],
        action: str,
        notifications: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Create compliance log entry."""
        return {
            "case_id": case_id,
            "timestamp": datetime.now().isoformat(),
            "applicant_id": applicant_data.get("applicant_id"),
            "credit_score": applicant_data.get("credit_score"),
            "loan_amount": applicant_data.get("loan_amount"),
            "decision": decision["decision"],
            "risk_score": decision.get("risk_score"),
            "is_eligible": decision.get("is_eligible"),
            "action_taken": action,
            "key_factors": [
                f["factor"] for f in decision.get("key_decision_factors", [])
            ],
            "notifications_count": len(notifications),
            "eligibility_check": {
                "credit_score_check": applicant_data.get("credit_score")
                >= ELIGIBILITY_CRITERIA.get("min_credit_score", 550),
                "income_check": applicant_data.get("monthly_income")
                >= ELIGIBILITY_CRITERIA.get("min_income", 15000),
            },
            "status": "Logged",
        }

    def _generate_summary(
        self,
        decision: Dict[str, Any],
        action: str,
        notifications: List[Dict[str, Any]],
        action_result: Dict[str, Any],
    ) -> str:
        """Generate human-readable summary."""
        summary_parts = [
            f"Action: {action}",
            f"Risk Score: {decision.get('risk_score')}/100",
            f"Confidence: {decision.get('confidence_percentage', 0):.1f}%",
            f"Notifications Sent: {len(notifications)}",
        ]

        if action_result.get("detail"):
            summary_parts.insert(1, f"Detail: {action_result.get('detail')}")

        return " | ".join(summary_parts)

    def _calculate_emi(
        self, principal: float, rate: float, tenure: int
    ) -> float:
        """Calculate EMI for notification."""
        if principal <= 0 or tenure <= 0:
            return 0

        monthly_rate = rate / 100 / 12
        if monthly_rate == 0:
            return principal / tenure

        emi = (
            principal
            * monthly_rate
            * (1 + monthly_rate) ** tenure
            / ((1 + monthly_rate) ** tenure - 1)
        )
        return round(emi, 2)
