"""
Unified State Management for LangGraph Agents.

Defines Pydantic models for agent state at each stage of processing.
"""

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field
from datetime import datetime


class ApplicantData(BaseModel):
    """Applicant information."""

    applicant_id: str
    age: int
    monthly_income: float
    employment_type: str
    credit_score: int
    location: str
    loan_amount: float
    tenure_months: int
    interest_rate: float
    existing_liabilities: float = 0.0


class IncomeStabilityAnalysis(BaseModel):
    """Income stability analysis result."""

    score: float
    level: str
    monthly_income: float
    employment_type: str
    recommendation: str
    factors: Dict[str, float]


class EmploymentRiskAnalysis(BaseModel):
    """Employment risk analysis result."""

    risk_score: float
    risk_level: str
    employment_type: str
    location: str
    age: int
    recommendation: str


class CreditHistoryAnalysis(BaseModel):
    """Credit history analysis result."""

    credit_score: int
    category: str
    trend: str
    score_percentile: float
    interpretation: str
    recommendation: str


class ApplicationCompletenessCheck(BaseModel):
    """Application completeness check result."""

    completeness_score: float
    is_complete: bool
    missing_fields: List[str]
    quality_issues: List[str]
    recommendations: List[str]


class ApplicantProfileState(BaseModel):
    """State for Applicant Profile Agent graph."""

    applicant_data: ApplicantData
    income_stability: Optional[IncomeStabilityAnalysis] = None
    employment_risk: Optional[EmploymentRiskAnalysis] = None
    credit_history: Optional[CreditHistoryAnalysis] = None
    completeness: Optional[ApplicationCompletenessCheck] = None
    overall_risk_score: float = 0.0
    overall_risk_level: str = ""
    summary_recommendation: str = ""
    llm_analysis: str = ""


class DTIAnalysisResult(BaseModel):
    """DTI analysis result."""

    dti_ratio: float
    dti_percentage: float
    risk_score: float
    risk_level: str
    recommendation: str
    factors: Dict[str, Any]


class CreditRiskResult(BaseModel):
    """Credit risk assessment result."""

    credit_score: int
    risk_score: float
    risk_level: str
    score_percentile: float
    factors: Dict[str, Any]
    recommendation: str


class LoanAmountRiskResult(BaseModel):
    """Loan amount risk assessment result."""

    loan_amount: float
    lti_ratio: float
    lti_percentage: float
    risk_score: float
    risk_level: str
    factors: Dict[str, Any]
    recommendation: str


class AnomalyDetectionResult(BaseModel):
    """Anomaly detection result."""

    anomaly_count: int
    anomaly_risk_score: float
    anomaly_risk_level: str
    anomalies: List[Dict[str, Any]]
    risk_flags: List[str]
    reasoning: str


class FinancialRiskState(BaseModel):
    """State for Financial Risk Agent graph."""

    applicant_data: ApplicantData
    dti_analysis: Optional[DTIAnalysisResult] = None
    credit_risk: Optional[CreditRiskResult] = None
    loan_amount_risk: Optional[LoanAmountRiskResult] = None
    anomaly_detection: Optional[AnomalyDetectionResult] = None
    combined_financial_risk_score: float = 0.0
    overall_risk_level: str = ""
    llm_reasoning: str = ""
    recommendation: str = ""


class LoanDecisionState(BaseModel):
    """State for Loan Decision Agent graph."""

    applicant_data: ApplicantData
    profile_analysis: Optional[ApplicantProfileState] = None
    financial_analysis: Optional[FinancialRiskState] = None
    decision: str = ""
    risk_score: float = 0.0
    risk_level: str = ""
    confidence_level: float = 0.0
    confidence_percentage: float = 0.0
    is_eligible: bool = False
    key_decision_factors: List[Union[Dict[str, Any], str]] = Field(default_factory=list)
    explanation: str = ""
    approval_conditions: List[Union[Dict[str, Any], str]] = Field(default_factory=list)
    recommended_loan_amount: Dict[str, Any] = Field(default_factory=dict)
    recommended_interest_rate: Dict[str, Any] = Field(default_factory=dict)
    llm_synthesis: str = ""


class ActionResult(BaseModel):
    """Result of action execution."""

    action: str
    case_id: str
    applicant_id: str
    status: str
    timestamp: str
    detail: str = ""


class NotificationMessage(BaseModel):
    """Notification message to send."""

    notification_type: str
    recipient: str
    channel: str
    subject: str
    message: str
    details: Optional[Dict[str, Any]] = None


class ComplianceLogEntry(BaseModel):
    """Compliance log entry."""

    case_id: str
    timestamp: str
    applicant_id: str
    decision: str
    risk_score: float
    action_taken: str
    key_factors: List[str]
    status: str = "Logged"


class ComplianceOrchestratorState(BaseModel):
    """State for Compliance Orchestrator graph."""

    applicant_data: ApplicantData
    decision_state: Optional[LoanDecisionState] = None
    case_id: str = ""
    action_taken: str = ""
    action_result: Optional[ActionResult] = None
    notifications: List[NotificationMessage] = Field(default_factory=list)
    compliance_log: Optional[ComplianceLogEntry] = None
    summary: str = ""
    timestamp: str = ""
