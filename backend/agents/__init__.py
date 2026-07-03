"""
Agents package for Intelligent Loan Approval System.

Provides intelligent analysis agents for loan applications.
Uses Claude Sonnet LLM with LangGraph for AI-powered decision making.
"""

# New LLM-powered agents (v2)
from .applicant_profile_agent_v2 import ApplicantProfileAgentV2
from .financial_risk_agent_v2 import FinancialRiskAnalysisAgentV2
from .loan_decision_agent_v2 import LoanDecisionAgentV2
from .compliance_orchestrator_v2 import ComplianceOrchestratorV2

# Legacy rule-based agents (kept for reference/fallback)
from .applicant_profile_agent import ApplicantProfileAgent
from .financial_risk_agent import FinancialRiskAnalysisAgent
from .loan_decision_agent import LoanDecisionAgent
from .compliance_orchestrator import ComplianceOrchestrator

__all__ = [
    # New LLM agents
    "ApplicantProfileAgentV2",
    "FinancialRiskAnalysisAgentV2",
    "LoanDecisionAgentV2",
    "ComplianceOrchestratorV2",
    # Legacy agents
    "ApplicantProfileAgent",
    "FinancialRiskAnalysisAgent",
    "LoanDecisionAgent",
    "ComplianceOrchestrator",
]
