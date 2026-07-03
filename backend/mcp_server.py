"""
MCP Server for Applicant Profile Analysis

Provides intelligent analysis tools for loan applicants:
- Income Stability Scoring
- Employment Risk Assessment
- Credit History Summarization
- Application Completeness Checking
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime
import json
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from enum import Enum

# Import existing utilities
from utils import (
    calculate_approval_score,
    get_approval_recommendation,
    validate_eligibility,
    get_credit_score_category,
    calculate_debt_to_income,
    calculate_loan_to_income,
    calculate_emi,
)
from config import (
    EMPLOYMENT_WEIGHTS,
    LOCATION_WEIGHTS,
    AGE_RISK_FACTORS,
    ELIGIBILITY_CRITERIA,
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# MCP SERVER SETUP
# ============================================================================

app = FastAPI(
    title="Applicant Profile Analysis MCP Server",
    description="MCP Server for intelligent applicant profile analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# RESPONSE MODELS
# ============================================================================


class StabilityLevel(str, Enum):
    """Income stability levels"""
    VERY_LOW = "Very Low"
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    EXCELLENT = "Excellent"


class RiskLevel(str, Enum):
    """Risk assessment levels"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    MINIMAL = "Minimal"


class CreditTrend(str, Enum):
    """Credit trend indicators"""
    IMPROVING = "Improving"
    STABLE = "Stable"
    DECLINING = "Declining"
    INSUFFICIENT = "Insufficient Data"


class CreditCategory(str, Enum):
    """Credit score categories"""
    EXCELLENT = "Excellent"
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"


class IncomeStabilityScore(BaseModel):
    """Income stability analysis"""
    score: float = Field(..., ge=0, le=100)
    level: StabilityLevel
    monthly_income: float
    min_income_threshold: float
    employment_type: str
    employment_stability_weight: float
    factors: Dict[str, Any] = Field(default_factory=dict)
    recommendation: str


class EmploymentRiskAssessment(BaseModel):
    """Employment risk analysis"""
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    employment_type: str
    employment_stability_weight: float
    location: str
    location_weight: float
    age: int
    age_factor: float
    factors: Dict[str, Any] = Field(default_factory=dict)
    recommendation: str


class CreditHistorySummary(BaseModel):
    """Credit history analysis"""
    credit_score: int
    category: CreditCategory
    trend: CreditTrend
    score_percentile: float
    factors: Dict[str, Any] = Field(default_factory=dict)
    interpretation: str
    recommendation: str


class CompletenessReport(BaseModel):
    """Application completeness analysis"""
    completeness_score: float = Field(..., ge=0, le=100)
    is_complete: bool
    total_required_fields: int
    completed_fields: int
    missing_fields: List[str] = Field(default_factory=list)
    inconsistency_flags: List[str] = Field(default_factory=list)
    quality_issues: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)


class ApplicantProfileSummary(BaseModel):
    """Complete applicant profile analysis"""
    applicant_id: str
    analysis_timestamp: datetime
    income_stability: IncomeStabilityScore
    employment_risk: EmploymentRiskAssessment
    credit_history: CreditHistorySummary
    application_completeness: CompletenessReport
    overall_risk_score: float = Field(..., ge=0, le=100)
    overall_risk_level: RiskLevel
    summary_recommendation: str


# ============================================================================
# APPLICANT PROFILE AGENT
# ============================================================================


class ApplicantProfileAgent:
    """
    Intelligent agent for comprehensive applicant profile analysis.
    Performs multi-dimensional assessment of loan applicants.
    """

    def __init__(self):
        """Initialize the agent"""
        self.logger = logger

    def analyze_income_stability(
        self,
        age: int,
        monthly_income: float,
        employment_type: str,
        loan_amount: float,
    ) -> IncomeStabilityScore:
        """
        Analyze income stability score (0-100).

        Factors:
        - Income level vs minimum threshold
        - Income-to-loan ratio
        - Employment type stability weight
        - Age-based income expectations

        Args:
            age: Applicant age
            monthly_income: Monthly income
            employment_type: Type of employment
            loan_amount: Requested loan amount

        Returns:
            IncomeStabilityScore with breakdown
        """
        # Base score
        base_score = 50.0

        # Minimum income check
        min_income_threshold = ELIGIBILITY_CRITERIA['min_income']
        income_adequacy = min(monthly_income / min_income_threshold, 2.0) * 25
        base_score += income_adequacy

        # Employment stability weight
        emp_weight = EMPLOYMENT_WEIGHTS.get(employment_type, 0.75)
        emp_factor = (emp_weight - 0.6) * 100  # Scale 0.6-1.0 to 0-40
        base_score += emp_factor * 0.15

        # Income to loan ratio (as monthly payment ability)
        annual_income = monthly_income * 12
        income_to_loan_ratio = (annual_income / loan_amount) * 100
        if income_to_loan_ratio > 200:
            loan_ability = 25
        elif income_to_loan_ratio > 100:
            loan_ability = 20
        elif income_to_loan_ratio > 50:
            loan_ability = 15
        else:
            loan_ability = 5
        base_score += loan_ability * 0.15

        # Age factor
        age_factor = (AGE_RISK_FACTORS.get(self._get_age_group(age), 0.8) - 0.6) * 100
        base_score += age_factor * 0.10

        # Normalize to 0-100
        final_score = min(max(base_score, 0), 100)

        # Determine level
        if final_score >= 85:
            level = StabilityLevel.EXCELLENT
            recommendation = "Income is very stable with strong repayment capacity"
        elif final_score >= 70:
            level = StabilityLevel.HIGH
            recommendation = "Income is stable with good repayment capacity"
        elif final_score >= 50:
            level = StabilityLevel.MEDIUM
            recommendation = "Income is adequate but should monitor repayment capacity"
        elif final_score >= 30:
            level = StabilityLevel.LOW
            recommendation = "Income may be insufficient; higher risk of default"
        else:
            level = StabilityLevel.VERY_LOW
            recommendation = "Income is very low relative to obligations; high risk"

        return IncomeStabilityScore(
            score=round(final_score, 2),
            level=level,
            monthly_income=monthly_income,
            min_income_threshold=min_income_threshold,
            employment_type=employment_type,
            employment_stability_weight=round(emp_weight, 3),
            factors={
                "income_adequacy_score": round(income_adequacy, 2),
                "employment_factor": round(emp_factor, 2),
                "loan_ability_score": round(loan_ability, 2),
                "age_factor": round(age_factor, 2),
            },
            recommendation=recommendation,
        )

    def evaluate_employment_risk(
        self,
        employment_type: str,
        location: str,
        age: int,
        monthly_income: float,
    ) -> EmploymentRiskAssessment:
        """
        Evaluate employment risk (0-100, lower = better).

        Factors:
        - Employment type stability
        - Location economic stability
        - Age and career stability
        - Income consistency indicators

        Args:
            employment_type: Type of employment
            location: Geographic location
            age: Applicant age
            monthly_income: Monthly income

        Returns:
            EmploymentRiskAssessment with breakdown
        """
        # Employment type risk (inverse of weight)
        emp_weight = EMPLOYMENT_WEIGHTS.get(employment_type, 0.75)
        emp_risk = (1 - emp_weight) * 100

        # Location risk
        loc_weight = LOCATION_WEIGHTS.get(location, 0.95)
        loc_risk = (1 - loc_weight) * 100

        # Age risk (career stability)
        age_factor = AGE_RISK_FACTORS.get(self._get_age_group(age), 0.8)
        age_risk = (1 - age_factor) * 100

        # Income stability as employment indicator
        if monthly_income >= 100000:
            income_stability = 10  # Low risk
        elif monthly_income >= 50000:
            income_stability = 20
        elif monthly_income >= 25000:
            income_stability = 30
        else:
            income_stability = 40  # Higher risk

        # Weighted combined risk
        total_risk = (
            emp_risk * 0.40
            + loc_risk * 0.25
            + age_risk * 0.20
            + income_stability * 0.15
        )

        final_risk = min(max(total_risk, 0), 100)

        # Determine risk level
        if final_risk < 20:
            level = RiskLevel.MINIMAL
            recommendation = "Employment situation is very stable; low risk"
        elif final_risk < 35:
            level = RiskLevel.LOW
            recommendation = "Employment is stable; acceptable risk profile"
        elif final_risk < 50:
            level = RiskLevel.MEDIUM
            recommendation = "Employment has some volatility; monitor closely"
        elif final_risk < 70:
            level = RiskLevel.HIGH
            recommendation = "Employment situation is unstable; higher risk of income loss"
        else:
            level = RiskLevel.CRITICAL
            recommendation = "Employment is highly unstable; critical risk"

        return EmploymentRiskAssessment(
            risk_score=round(final_risk, 2),
            risk_level=level,
            employment_type=employment_type,
            employment_stability_weight=round(emp_weight, 3),
            location=location,
            location_weight=round(loc_weight, 3),
            age=age,
            age_factor=round(age_factor, 3),
            factors={
                "employment_risk": round(emp_risk, 2),
                "location_risk": round(loc_risk, 2),
                "age_risk": round(age_risk, 2),
                "income_stability": round(income_stability, 2),
            },
            recommendation=recommendation,
        )

    def summarize_credit_history(
        self,
        credit_score: int,
        existing_liabilities: float,
        monthly_income: float,
        tenure_months: int,
        loan_amount: float,
        interest_rate: float,
    ) -> CreditHistorySummary:
        """
        Summarize credit history and creditworthiness.

        Factors:
        - Credit score and category
        - Debt burden (existing liabilities)
        - Payment capacity (income to debt)
        - Trend indicators

        Args:
            credit_score: Credit score (300-900)
            existing_liabilities: Total liabilities
            monthly_income: Monthly income
            tenure_months: Loan tenure
            loan_amount: Loan amount
            interest_rate: Interest rate

        Returns:
            CreditHistorySummary with interpretation
        """
        # Credit category
        category = CreditCategory(get_credit_score_category(credit_score))

        # Score percentile (rough estimation)
        percentile = ((credit_score - 300) / 600) * 100

        # Debt trend indicator
        dti = calculate_debt_to_income(
            monthly_income,
            existing_liabilities,
            loan_amount,
            tenure_months,
            interest_rate,
        )

        # Determine trend
        if existing_liabilities == 0:
            trend = CreditTrend.INSUFFICIENT
            trend_text = "No prior debt history available"
        elif dti < 30:
            trend = CreditTrend.IMPROVING
            trend_text = "Low debt burden suggests improving financial health"
        elif dti < 45:
            trend = CreditTrend.STABLE
            trend_text = "Stable debt profile within acceptable range"
        else:
            trend = CreditTrend.DECLINING
            trend_text = "High debt burden suggests financial stress"

        # Interpretation
        if category == CreditCategory.EXCELLENT:
            interpretation = "Excellent credit history; very low default risk"
            recommendation = "Approve with favorable terms"
        elif category == CreditCategory.GOOD:
            interpretation = "Good credit history; acceptable default risk"
            recommendation = "Approve with standard terms"
        elif category == CreditCategory.FAIR:
            interpretation = "Fair credit history; moderate default risk"
            recommendation = "Approve with enhanced monitoring"
        else:  # POOR
            interpretation = "Poor credit history; high default risk"
            recommendation = "Consider additional security or higher interest rate"

        return CreditHistorySummary(
            credit_score=credit_score,
            category=category,
            trend=trend,
            score_percentile=round(percentile, 1),
            factors={
                "trend_text": trend_text,
                "existing_liabilities": existing_liabilities,
                "debt_to_income_ratio": round(dti, 2),
            },
            interpretation=interpretation,
            recommendation=recommendation,
        )

    def check_application_completeness(
        self,
        applicant_data: Dict[str, Any],
    ) -> CompletenessReport:
        """
        Check application completeness and data quality.

        Validates:
        - All required fields present
        - Data consistency
        - Value reasonableness
        - No obvious data quality issues

        Args:
            applicant_data: Application data dictionary

        Returns:
            CompletenessReport with issues flagged
        """
        # Required fields
        required_fields = [
            "applicant_id",
            "age",
            "monthly_income",
            "employment_type",
            "credit_score",
            "location",
            "loan_amount",
            "tenure_months",
            "interest_rate",
        ]

        # Check for missing fields
        missing_fields = []
        for field in required_fields:
            if field not in applicant_data or applicant_data[field] is None:
                missing_fields.append(field)

        completed_fields = len(required_fields) - len(missing_fields)

        # Check for inconsistencies
        inconsistency_flags = []
        quality_issues = []
        recommendations = []

        if applicant_data.get("monthly_income", 0) > 0:
            # Income to loan ratio check
            annual_income = applicant_data["monthly_income"] * 12
            if applicant_data.get("loan_amount", 0) > annual_income * 5:
                inconsistency_flags.append(
                    "Loan amount is unusually high relative to annual income"
                )
                recommendations.append(
                    "Verify loan amount and income are correct"
                )

        # Credit score range check
        credit_score = applicant_data.get("credit_score", 0)
        if credit_score < 300 or credit_score > 900:
            quality_issues.append(f"Credit score {credit_score} is outside normal range")
            recommendations.append("Verify credit score with bureau")

        # Age reasonableness
        age = applicant_data.get("age", 0)
        if age < 21 or age > 75:
            quality_issues.append(f"Age {age} may indicate data entry error")
            recommendations.append("Verify applicant age")

        # Tenure reasonableness
        tenure = applicant_data.get("tenure_months", 0)
        if tenure < 6 or tenure > 360:
            quality_issues.append(
                f"Tenure {tenure} months is outside typical range"
            )

        # Calculate completeness score
        completeness_pct = (completed_fields / len(required_fields)) * 100

        # Add data quality factor
        if not quality_issues and not inconsistency_flags:
            completeness_pct = min(completeness_pct + 10, 100)

        return CompletenessReport(
            completeness_score=round(completeness_pct, 1),
            is_complete=(len(missing_fields) == 0 and len(quality_issues) == 0),
            total_required_fields=len(required_fields),
            completed_fields=completed_fields,
            missing_fields=missing_fields,
            inconsistency_flags=inconsistency_flags,
            quality_issues=quality_issues,
            recommendations=recommendations if recommendations else ["All checks passed"],
        )

    def generate_profile_summary(
        self,
        applicant_data: Dict[str, Any],
    ) -> ApplicantProfileSummary:
        """
        Generate complete applicant profile summary.

        Combines all analysis dimensions into comprehensive profile.

        Args:
            applicant_data: Complete application data

        Returns:
            ApplicantProfileSummary with all analyses
        """
        # Perform all analyses
        income_stability = self.analyze_income_stability(
            age=applicant_data["age"],
            monthly_income=applicant_data["monthly_income"],
            employment_type=applicant_data["employment_type"],
            loan_amount=applicant_data["loan_amount"],
        )

        employment_risk = self.evaluate_employment_risk(
            employment_type=applicant_data["employment_type"],
            location=applicant_data["location"],
            age=applicant_data["age"],
            monthly_income=applicant_data["monthly_income"],
        )

        credit_history = self.summarize_credit_history(
            credit_score=applicant_data["credit_score"],
            existing_liabilities=applicant_data.get("existing_liabilities", 0),
            monthly_income=applicant_data["monthly_income"],
            tenure_months=applicant_data["tenure_months"],
            loan_amount=applicant_data["loan_amount"],
            interest_rate=applicant_data["interest_rate"],
        )

        completeness = self.check_application_completeness(applicant_data)

        # Calculate overall risk score
        # Combine multiple factors
        income_risk = 100 - income_stability.score  # Inverse of stability
        employment_risk_score = employment_risk.risk_score
        credit_risk = self._get_credit_risk_score(credit_history.category)
        completeness_risk = 100 - completeness.completeness_score

        overall_risk = (
            income_risk * 0.25
            + employment_risk_score * 0.30
            + credit_risk * 0.30
            + completeness_risk * 0.15
        )

        overall_risk = min(max(overall_risk, 0), 100)

        # Determine overall risk level
        if overall_risk < 20:
            risk_level = RiskLevel.MINIMAL
            recommendation = "Very low-risk applicant; recommend approval"
        elif overall_risk < 35:
            risk_level = RiskLevel.LOW
            recommendation = "Low-risk applicant; recommend approval"
        elif overall_risk < 50:
            risk_level = RiskLevel.MEDIUM
            recommendation = "Medium-risk applicant; approve with monitoring"
        elif overall_risk < 70:
            risk_level = RiskLevel.HIGH
            recommendation = "High-risk applicant; consider additional security"
        else:
            risk_level = RiskLevel.CRITICAL
            recommendation = "Critical-risk applicant; recommend rejection or significant risk mitigation"

        return ApplicantProfileSummary(
            applicant_id=applicant_data["applicant_id"],
            analysis_timestamp=datetime.utcnow(),
            income_stability=income_stability,
            employment_risk=employment_risk,
            credit_history=credit_history,
            application_completeness=completeness,
            overall_risk_score=round(overall_risk, 2),
            overall_risk_level=risk_level,
            summary_recommendation=recommendation,
        )

    # ============================================================================
    # HELPER METHODS
    # ============================================================================

    def _get_age_group(self, age: int) -> str:
        """Determine age group"""
        if age < 26:
            return "Young (18-25)"
        elif age <= 45:
            return "Working Age (26-45)"
        elif age <= 60:
            return "Senior (46-60)"
        else:
            return "Retirement (60+)"

    def _get_credit_risk_score(self, category: CreditCategory) -> float:
        """Convert credit category to risk score (0-100, higher = more risk)"""
        mapping = {
            CreditCategory.EXCELLENT: 10,
            CreditCategory.GOOD: 25,
            CreditCategory.FAIR: 45,
            CreditCategory.POOR: 70,
        }
        return mapping.get(category, 50)


# ============================================================================
# MCP TOOL ENDPOINTS
# ============================================================================

# Initialize agent
agent = ApplicantProfileAgent()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "Applicant Profile Agent MCP Server"}


@app.post("/mcp/tools/analyze-income-stability", response_model=IncomeStabilityScore)
async def mcp_analyze_income_stability(
    age: int = Query(...),
    monthly_income: float = Query(...),
    employment_type: str = Query(...),
    loan_amount: float = Query(...),
):
    """MCP Tool: Analyze income stability"""
    try:
        result = agent.analyze_income_stability(
            age=age,
            monthly_income=monthly_income,
            employment_type=employment_type,
            loan_amount=loan_amount,
        )
        return result
    except Exception as e:
        logger.error(f"Error analyzing income stability: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/mcp/tools/evaluate-employment-risk", response_model=EmploymentRiskAssessment
)
async def mcp_evaluate_employment_risk(
    employment_type: str = Query(...),
    location: str = Query(...),
    age: int = Query(...),
    monthly_income: float = Query(...),
):
    """MCP Tool: Evaluate employment risk"""
    try:
        result = agent.evaluate_employment_risk(
            employment_type=employment_type,
            location=location,
            age=age,
            monthly_income=monthly_income,
        )
        return result
    except Exception as e:
        logger.error(f"Error evaluating employment risk: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post(
    "/mcp/tools/summarize-credit-history", response_model=CreditHistorySummary
)
async def mcp_summarize_credit_history(
    credit_score: int = Query(...),
    existing_liabilities: float = Query(0),
    monthly_income: float = Query(...),
    tenure_months: int = Query(...),
    loan_amount: float = Query(...),
    interest_rate: float = Query(...),
):
    """MCP Tool: Summarize credit history"""
    try:
        result = agent.summarize_credit_history(
            credit_score=credit_score,
            existing_liabilities=existing_liabilities,
            monthly_income=monthly_income,
            tenure_months=tenure_months,
            loan_amount=loan_amount,
            interest_rate=interest_rate,
        )
        return result
    except Exception as e:
        logger.error(f"Error summarizing credit history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp/tools/check-completeness", response_model=CompletenessReport)
async def mcp_check_completeness(data: Dict[str, Any]):
    """MCP Tool: Check application completeness"""
    try:
        result = agent.check_application_completeness(data)
        return result
    except Exception as e:
        logger.error(f"Error checking completeness: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp/tools/profile-summary", response_model=ApplicantProfileSummary)
async def mcp_profile_summary(data: Dict[str, Any]):
    """MCP Tool: Generate complete applicant profile summary"""
    try:
        result = agent.generate_profile_summary(data)
        return result
    except Exception as e:
        logger.error(f"Error generating profile summary: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001, log_level="info")
