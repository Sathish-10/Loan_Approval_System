from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Optional, Dict, Any
from datetime import date, time, datetime
from enum import Enum


# ============================================================================
# ENUMS
# ============================================================================

class EmploymentType(str, Enum):
    """Employment type options"""
    SALARIED = "Salaried"
    SELF_EMPLOYED = "Self-Employed"
    BUSINESS_OWNER = "Business Owner"
    FREELANCER = "Freelancer"
    RETIRED = "Retired"


class LocationType(str, Enum):
    """Location type options"""
    URBAN = "Urban"
    SEMI_URBAN = "Semi-Urban"
    RURAL = "Rural"


class ApprovalStatus(str, Enum):
    """Approval status"""
    APPROVED = "Approved"
    CONDITIONAL_APPROVAL = "Conditional Approval"
    UNDER_REVIEW = "Under Review"
    REJECTED = "Rejected"
    INELIGIBLE = "Ineligible"


# ============================================================================
# REQUEST MODELS (Input Validation)
# ============================================================================

class LoanApplicationRequest(BaseModel):
    """
    Loan application request model with comprehensive validation.
    All fields from the Streamlit UI form.
    """

    # Applicant Information
    applicant_id: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Unique identifier for the applicant"
    )

    age: int = Field(
        ...,
        ge=18,
        le=100,
        description="Age of the applicant in years"
    )

    monthly_income: float = Field(
        ...,
        gt=0,
        le=100000000,
        description="Monthly income in Indian Rupees"
    )

    employment_type: EmploymentType = Field(
        ...,
        description="Type of employment"
    )

    # Credit & Financial Information
    credit_score: int = Field(
        ...,
        ge=300,
        le=900,
        description="Credit score on CIBIL/Equifax scale (300-900)"
    )

    existing_liabilities: float = Field(
        default=0,
        ge=0,
        le=100000000,
        description="Total outstanding loans/liabilities in Rupees"
    )

    location: LocationType = Field(
        ...,
        description="Geographic location type"
    )

    # Loan Details
    loan_amount: float = Field(
        ...,
        ge=10000,
        le=100000000,
        description="Requested loan amount in Rupees"
    )

    tenure_months: int = Field(
        ...,
        ge=1,
        le=360,
        description="Loan repayment period in months"
    )

    interest_rate: float = Field(
        ...,
        ge=1.0,
        le=25.0,
        description="Expected annual interest rate in percentage"
    )

    # Application Metadata
    application_date: Optional[date] = Field(
        default=None,
        description="Date of loan application (defaults to today)"
    )

    application_time: Optional[time] = Field(
        default=None,
        description="Time of loan application (defaults to current time)"
    )

    class Config:
        use_enum_values = False
        schema_extra = {
            "example": {
                "applicant_id": "APP001",
                "age": 35,
                "monthly_income": 75000,
                "employment_type": "Salaried",
                "credit_score": 720,
                "existing_liabilities": 500000,
                "location": "Urban",
                "loan_amount": 500000,
                "tenure_months": 60,
                "interest_rate": 8.5,
                "application_date": "2026-07-01",
                "application_time": "10:30:00"
            }
        }

    @field_validator('application_date')
    @classmethod
    def validate_application_date(cls, v):
        """Ensure application date is not in the future"""
        if v > date.today():
            raise ValueError("Application date cannot be in the future")
        return v


# ============================================================================
# RESPONSE MODELS (Output)
# ============================================================================

class ApprovalDecision(BaseModel):
    """Approval decision details"""

    status: ApprovalStatus
    score: float = Field(..., ge=0, le=1, description="Approval score (0-1)")
    recommendation: str = Field(..., description="Approval recommendation")
    is_eligible: bool = Field(..., description="Meets minimum eligibility criteria")
    confidence: float = Field(..., ge=0, le=1, description="Confidence level (0-1)")
    ineligibility_reasons: List[str] = Field(
        default_factory=list,
        description="List of reasons if ineligible"
    )

    class Config:
        schema_extra = {
            "example": {
                "status": "Approved",
                "score": 0.78,
                "recommendation": "Strong Approval",
                "is_eligible": True,
                "confidence": 0.85,
                "ineligibility_reasons": []
            }
        }


class CalculatedMetrics(BaseModel):
    """Auto-calculated metrics"""

    monthly_emi: float = Field(..., description="Estimated monthly EMI")
    debt_to_income_ratio: float = Field(
        ...,
        description="Debt-to-Income ratio in percentage"
    )
    loan_to_income_ratio: float = Field(
        ...,
        description="Loan-to-Income ratio in percentage"
    )
    credit_score_category: str = Field(
        ...,
        description="Category based on credit score (Excellent/Good/Fair/Poor)"
    )

    class Config:
        schema_extra = {
            "example": {
                "monthly_emi": 10224.50,
                "debt_to_income_ratio": 13.37,
                "loan_to_income_ratio": 66.67,
                "credit_score_category": "Good"
            }
        }


class LoanApplicationResponse(BaseModel):
    """
    Complete loan application response with all data and calculations.
    Used for GET operations and POST responses.
    """

    # Original Request Data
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
    application_date: date
    application_time: time

    # Calculated Fields
    timestamp: datetime = Field(..., description="Application submission timestamp")
    metrics: CalculatedMetrics
    approval_decision: ApprovalDecision

    # Status
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        schema_extra = {
            "example": {
                "applicant_id": "APP001",
                "age": 35,
                "monthly_income": 75000,
                "employment_type": "Salaried",
                "credit_score": 720,
                "existing_liabilities": 500000,
                "location": "Urban",
                "loan_amount": 500000,
                "tenure_months": 60,
                "interest_rate": 8.5,
                "application_date": "2026-07-01",
                "application_time": "10:30:00",
                "timestamp": "2026-07-01T10:30:00Z",
                "metrics": {
                    "monthly_emi": 10224.50,
                    "debt_to_income_ratio": 13.37,
                    "loan_to_income_ratio": 66.67,
                    "credit_score_category": "Good"
                },
                "approval_decision": {
                    "status": "Approved",
                    "score": 0.78,
                    "recommendation": "Strong Approval",
                    "is_eligible": True,
                    "confidence": 0.85,
                    "ineligibility_reasons": []
                },
                "created_at": "2026-07-01T10:30:00Z",
                "updated_at": "2026-07-01T10:30:00Z"
            }
        }


class ApplicationSummary(BaseModel):
    """
    Lightweight summary for list responses.
    Contains essential information without full details.
    """

    applicant_id: str
    age: int
    monthly_income: float
    credit_score: int
    loan_amount: float
    tenure_months: int
    approval_status: ApprovalStatus
    approval_score: float
    employment_type: str
    location: str
    application_date: date
    created_at: datetime

    class Config:
        schema_extra = {
            "example": {
                "applicant_id": "APP001",
                "age": 35,
                "monthly_income": 75000,
                "credit_score": 720,
                "loan_amount": 500000,
                "tenure_months": 60,
                "approval_status": "Approved",
                "approval_score": 0.78,
                "employment_type": "Salaried",
                "location": "Urban",
                "application_date": "2026-07-01",
                "created_at": "2026-07-01T10:30:00Z"
            }
        }


class PaginatedResponse(BaseModel):
    """Paginated list response"""

    total: int = Field(..., description="Total number of records")
    skip: int = Field(..., description="Number of records skipped")
    limit: int = Field(..., description="Number of records returned")
    data: List[ApplicationSummary]

    class Config:
        schema_extra = {
            "example": {
                "total": 100,
                "skip": 0,
                "limit": 10,
                "data": []
            }
        }


class AnalyticsSummary(BaseModel):
    """Analytics summary statistics"""

    total_applications: int
    avg_credit_score: float
    avg_income: float
    avg_loan_amount: float
    avg_debt_to_income_ratio: float
    total_loan_volume: float
    approval_rate: float = Field(..., description="Percentage of approved applications")

    class Config:
        schema_extra = {
            "example": {
                "total_applications": 100,
                "avg_credit_score": 720.5,
                "avg_income": 75000,
                "avg_loan_amount": 500000,
                "avg_debt_to_income_ratio": 13.5,
                "total_loan_volume": 50000000,
                "approval_rate": 75.5
            }
        }


# ============================================================================
# ERROR MODELS
# ============================================================================

class ErrorDetail(BaseModel):
    """Individual error detail"""
    field: Optional[str] = Field(default=None, description="Field that caused error")
    message: str = Field(..., description="Error message")
    value: Optional[Any] = Field(default=None, description="Value that caused error")


class ErrorResponse(BaseModel):
    """Standardized error response"""

    success: bool = Field(default=False)
    error: Dict[str, Any] = Field(...)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        schema_extra = {
            "example": {
                "success": False,
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Input validation failed",
                    "details": [
                        {
                            "field": "credit_score",
                            "message": "Credit score must be between 300 and 900",
                            "value": 250
                        }
                    ]
                },
                "timestamp": "2026-07-01T10:30:00Z"
            }
        }


class SuccessResponse(BaseModel):
    """Standardized success response"""

    success: bool = Field(default=True)
    data: Any
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "data": {},
                "timestamp": "2026-07-01T10:30:00Z"
            }
        }


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str = "ok"
    version: str = "1.0.0"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        schema_extra = {
            "example": {
                "status": "ok",
                "version": "1.0.0",
                "timestamp": "2026-07-01T10:30:00Z"
            }
        }


# ============================================================================
# FINANCIAL RISK ANALYSIS SCHEMAS
# ============================================================================

class RiskLevel(str, Enum):
    """Risk level classification"""
    MINIMAL = "Minimal"
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class DTIAnalysisResponse(BaseModel):
    """DTI ratio analysis response"""
    dti_ratio: float = Field(..., ge=0, description="DTI ratio (0-1 scale)")
    dti_percentage: float = Field(..., ge=0, description="DTI percentage")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score (0-100)")
    risk_level: str = Field(..., description="Risk level classification")
    max_dti_threshold: float = Field(..., description="Maximum allowed DTI")
    is_within_threshold: bool = Field(..., description="Whether within threshold")
    factors: Dict[str, Any] = Field(..., description="Detailed factors breakdown")
    recommendation: str = Field(..., description="Actionable recommendation")


class CreditRiskResponse(BaseModel):
    """Credit score risk assessment response"""
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    credit_score_category: str = Field(..., description="Credit category")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score (0-100)")
    risk_level: str = Field(..., description="Risk level classification")
    score_percentile: float = Field(..., ge=0, le=100, description="Score percentile")
    risk_interpretation: str = Field(..., description="Risk interpretation")
    factors: Dict[str, Any] = Field(..., description="Detailed factors")
    recommendation: str = Field(..., description="Recommendation")


class LoanAmountRiskResponse(BaseModel):
    """Loan amount risk evaluation response"""
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    lti_ratio: float = Field(..., ge=0, description="Loan-to-Income ratio")
    lti_percentage: float = Field(..., ge=0, description="LTI percentage")
    max_lti_threshold: float = Field(..., description="Maximum allowed LTI")
    is_within_lti_threshold: bool = Field(..., description="Whether within threshold")
    risk_score: int = Field(..., ge=0, le=100, description="Risk score (0-100)")
    risk_level: str = Field(..., description="Risk level classification")
    factors: Dict[str, Any] = Field(..., description="Detailed factors")
    reasoning: str = Field(..., description="Risk reasoning")
    recommendation: str = Field(..., description="Recommendation")


class AnomalyDetail(BaseModel):
    """Individual anomaly detail"""
    type: str = Field(..., description="Anomaly type")
    description: str = Field(..., description="Anomaly description")
    value: Any = Field(..., description="Anomaly value")
    threshold: Any = Field(..., description="Threshold value")
    severity: str = Field(..., description="Severity level")


class AnomalyDetectionResponse(BaseModel):
    """Anomaly detection response"""
    anomaly_count: int = Field(..., ge=0, description="Number of anomalies")
    anomaly_risk_score: float = Field(..., ge=0, le=100, description="Anomaly risk score")
    anomaly_risk_level: str = Field(..., description="Risk level classification")
    anomalies: List[AnomalyDetail] = Field(..., description="List of detected anomalies")
    risk_flags: List[str] = Field(..., description="Risk flags for rule engines")
    reasoning: str = Field(..., description="Anomaly reasoning")


class FinancialRiskSummaryResponse(BaseModel):
    """Complete financial risk analysis summary"""
    applicant_id: str = Field(..., description="Applicant identifier")
    dti_analysis: DTIAnalysisResponse = Field(..., description="DTI analysis")
    credit_score_risk: CreditRiskResponse = Field(..., description="Credit risk assessment")
    loan_amount_risk: LoanAmountRiskResponse = Field(..., description="Loan amount risk")
    anomaly_detection: AnomalyDetectionResponse = Field(..., description="Anomaly detection")
    combined_financial_risk_score: float = Field(..., ge=0, le=100, description="Combined risk score")
    overall_risk_level: str = Field(..., description="Overall risk level")
    reasoning: str = Field(..., description="Comprehensive reasoning")
    recommendation: str = Field(..., description="Final recommendation")


# ============================================================================
# LOAN DECISION SCHEMAS
# ============================================================================

class DecisionClassification(str, Enum):
    """Lending decision classification"""
    APPROVED = "Approved"
    CONDITIONAL_APPROVAL = "Conditional Approval"
    REVIEW_REQUIRED = "Review Required"
    REJECTED = "Rejected"


class DecisionFactorImpact(str, Enum):
    """Impact level of decision factor"""
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    NEUTRAL = "Neutral"


class DecisionFactor(BaseModel):
    """Individual decision factor"""
    factor: str = Field(..., description="Factor name")
    impact: str = Field(..., description="Impact (Positive/Negative/Neutral)")
    weight: str = Field(..., description="Factor weight (High/Medium/Low)")
    description: str = Field(..., description="Factor description")


class ApprovalCondition(BaseModel):
    """Condition for approval if applicable"""
    condition: str = Field(..., description="Condition name")
    detail: str = Field(..., description="Condition detail")
    priority: str = Field(..., description="Priority (High/Medium/Low)")


class LoanRecommendation(BaseModel):
    """Recommended loan adjustments"""
    current_loan_amount: float = Field(..., description="Current loan amount")
    recommended_loan_amount: float = Field(..., description="Recommended loan amount")
    difference: float = Field(..., description="Difference in amount")
    recommendation: str = Field(..., description="Recommendation (Maintain/Reduce/Increase)")
    reduction_percentage: Optional[float] = Field(default=None, description="Reduction percentage if applicable")


class InterestRateRecommendation(BaseModel):
    """Recommended interest rate adjustment"""
    current_rate: float = Field(..., description="Current interest rate")
    recommended_rate: float = Field(..., description="Recommended interest rate")
    rate_adjustment: float = Field(..., description="Rate adjustment in %")
    interpretation: str = Field(..., description="Rate interpretation")


class SubAnalysisSummary(BaseModel):
    """Summary from sub-agent analysis"""
    risk_score: float = Field(..., description="Risk score from agent")
    risk_level: str = Field(..., description="Risk level classification")
    summary: str = Field(..., description="Summary recommendation")


class LendingDecisionResponse(BaseModel):
    """Complete lending decision response"""
    applicant_id: str = Field(..., description="Applicant identifier")
    decision: str = Field(..., description="Final decision (Approved/Conditional/Review/Rejected)")
    risk_score: float = Field(..., ge=0, le=100, description="Combined risk score")
    risk_level: str = Field(..., description="Risk level (Minimal/Low/Medium/High/Critical)")
    confidence_level: float = Field(..., ge=0, le=1, description="Confidence level (0-1)")
    confidence_percentage: float = Field(..., ge=0, le=100, description="Confidence percentage")
    is_eligible: bool = Field(..., description="Whether applicant meets minimum criteria")
    key_decision_factors: List[DecisionFactor] = Field(..., description="Key factors influencing decision")
    explanation: str = Field(..., description="Detailed explanation")
    approval_conditions: List[ApprovalCondition] = Field(..., description="Conditions if approved")
    recommended_loan_amount: LoanRecommendation = Field(..., description="Loan amount recommendation")
    recommended_interest_rate: InterestRateRecommendation = Field(..., description="Interest rate recommendation")
    sub_analyses: Dict[str, SubAnalysisSummary] = Field(..., description="Sub-analyses from both agents")


class DecisionRationaleResponse(BaseModel):
    """Detailed rationale for lending decision"""
    applicant_id: str = Field(..., description="Applicant identifier")
    decision: str = Field(..., description="Final decision")
    rationale: Dict[str, Any] = Field(..., description="Decision rationale with scores")
    profile_insights: Dict[str, Any] = Field(..., description="Profile agent insights")
    financial_insights: Dict[str, Any] = Field(..., description="Financial agent insights")
    key_factors: List[DecisionFactor] = Field(..., description="Key decision factors")
    approval_conditions: List[ApprovalCondition] = Field(..., description="Approval conditions")
    alternative_recommendations: List[Dict[str, str]] = Field(..., description="Alternative paths")


class PortfolioStatistics(BaseModel):
    """Portfolio statistics"""
    average_risk_score: float = Field(..., description="Average risk score")
    average_confidence: float = Field(..., description="Average confidence level")
    min_risk_score: float = Field(..., description="Minimum risk score")
    max_risk_score: float = Field(..., description="Maximum risk score")


class PortfolioSummary(BaseModel):
    """Portfolio summary statistics"""
    total_applicants: int = Field(..., description="Total applicants")
    approved: int = Field(..., description="Number approved")
    approved_percentage: float = Field(..., description="Approval percentage")
    conditional: int = Field(..., description="Number with conditional approval")
    review_required: int = Field(..., description="Number requiring review")
    rejected: int = Field(..., description="Number rejected")
    rejected_percentage: float = Field(..., description="Rejection percentage")


class ComparisonResponse(BaseModel):
    """Response from comparing multiple applicants"""
    total_applicants: int = Field(..., description="Total applicants compared")
    decisions: List[LendingDecisionResponse] = Field(..., description="Individual decisions")
    summary: PortfolioSummary = Field(..., description="Portfolio summary")
    statistics: PortfolioStatistics = Field(..., description="Portfolio statistics")
    portfolio_insights: Dict[str, Any] = Field(..., description="Portfolio insights and recommendations")


# ============================================================================
# COMPLIANCE & NOTIFICATION SCHEMAS
# ============================================================================

class ActionType(str, Enum):
    """Type of action taken"""
    APPROVED = "Approved"
    CONDITIONAL_APPROVAL = "Conditional Approval"
    UNDER_REVIEW = "Under Review"
    REJECTED = "Rejected"
    ESCALATED = "Escalated"


class NotificationType(str, Enum):
    """Type of notification"""
    APPROVAL = "Approval"
    CONDITIONAL = "Conditional Approval"
    REJECTION = "Rejection"
    UNDER_REVIEW = "Under Review"
    ACTION_REQUIRED = "Action Required"
    COMPLIANCE_ALERT = "Compliance Alert"


class Notification(BaseModel):
    """Notification details"""
    type: str = Field(..., description="Notification type")
    recipient: str = Field(..., description="Recipient (applicant ID or team)")
    channel: str = Field(..., description="Channel (Email, SMS, Internal System)")
    subject: str = Field(..., description="Notification subject")
    message: str = Field(..., description="Notification message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional details")
    conditions: Optional[List[str]] = Field(default=None, description="Conditions (if applicable)")


class ActionResult(BaseModel):
    """Result of action execution"""
    action: str = Field(..., description="Action taken")
    case_id: str = Field(..., description="Case ID")
    applicant_id: str = Field(..., description="Applicant ID")
    status: str = Field(..., description="Execution status")
    timestamp: str = Field(..., description="Timestamp of execution")
    detail: Optional[str] = Field(default=None, description="Action detail")
    next_step: str = Field(..., description="Next step in workflow")
    loan_amount: Optional[float] = Field(default=None, description="Loan amount (if approved)")
    interest_rate: Optional[float] = Field(default=None, description="Interest rate (if approved)")
    tenure: Optional[int] = Field(default=None, description="Tenure in months (if approved)")
    reason: Optional[str] = Field(default=None, description="Reason (if rejected)")
    conditions_count: Optional[int] = Field(default=None, description="Number of conditions")
    conditions: Optional[List[ApprovalCondition]] = Field(default=None, description="Conditions")


class ComplianceLog(BaseModel):
    """Compliance logging entry"""
    case_id: str = Field(..., description="Case ID")
    timestamp: str = Field(..., description="Timestamp of action")
    applicant_id: str = Field(..., description="Applicant ID")
    credit_score: int = Field(..., description="Credit score")
    loan_amount: float = Field(..., description="Loan amount")
    decision: str = Field(..., description="Decision made")
    risk_score: float = Field(..., description="Risk score")
    is_eligible: bool = Field(..., description="Eligibility status")
    action_taken: str = Field(..., description="Action taken")
    key_factors: List[str] = Field(..., description="Key decision factors")
    notifications_count: int = Field(..., description="Number of notifications sent")
    eligibility_check: Dict[str, bool] = Field(..., description="Eligibility checks")
    status: str = Field(..., description="Log status")


class CaseInfo(BaseModel):
    """Basic case information"""
    case_id: str = Field(..., description="Case ID")
    applicant_id: str = Field(..., description="Applicant ID")
    decision: str = Field(..., description="Decision")
    action: str = Field(..., description="Action taken")
    timestamp: str = Field(..., description="Timestamp")


class OrchestrationResponse(BaseModel):
    """Complete orchestration response"""
    case_id: str = Field(..., description="Unique case ID")
    action_taken: str = Field(..., description="Action executed")
    notifications_sent: List[Notification] = Field(..., description="Notifications sent")
    compliance_logged: bool = Field(..., description="Whether logged for compliance")
    timestamp: str = Field(..., description="Timestamp of orchestration")
    summary: str = Field(..., description="One-line summary")
    action_result: ActionResult = Field(..., description="Detailed action result")
    decision_details: LendingDecisionResponse = Field(..., description="Lending decision details")


class CaseStatusResponse(BaseModel):
    """Case status response"""
    case_id: str = Field(..., description="Case ID")
    applicant_id: Optional[str] = Field(default=None, description="Applicant ID")
    decision: Optional[str] = Field(default=None, description="Decision")
    action: Optional[str] = Field(default=None, description="Action taken")
    notifications_sent: Optional[int] = Field(default=None, description="Number of notifications")
    timestamp: Optional[str] = Field(default=None, description="Timestamp")
    compliance_status: Optional[str] = Field(default=None, description="Compliance status")
    error: Optional[str] = Field(default=None, description="Error message (if not found)")


class CaseListResponse(BaseModel):
    """Response from listing cases"""
    total_cases: int = Field(..., description="Total cases processed")
    filtered_cases: int = Field(..., description="Cases matching filter")
    limit: int = Field(..., description="Limit applied")
    cases: List[CaseInfo] = Field(..., description="List of cases")


class ActionsSummary(BaseModel):
    """Summary of actions taken"""
    approved: int = Field(..., description="Number approved")
    approved_percentage: float = Field(..., description="Approval percentage")
    conditional: int = Field(..., description="Conditional approvals")
    under_review: int = Field(..., description="Under review")
    rejected: int = Field(..., description="Number rejected")
    rejected_percentage: float = Field(..., description="Rejection percentage")


class ComplianceReportResponse(BaseModel):
    """Compliance report response"""
    total_cases_processed: int = Field(..., description="Total cases")
    actions_summary: ActionsSummary = Field(..., description="Actions summary")
    timestamp: str = Field(..., description="Report timestamp")
    compliance_log: Optional[ComplianceLog] = Field(default=None, description="Specific compliance log")
    case_id: Optional[str] = Field(default=None, description="Case ID (if specific)")
    error: Optional[str] = Field(default=None, description="Error message (if any)")
