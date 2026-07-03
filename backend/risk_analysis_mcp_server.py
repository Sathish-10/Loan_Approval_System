"""
Financial Risk Analysis MCP Server - RiskRulesDB

FastAPI-based MCP Server providing financial risk analysis tools for Claude AI agents.
Exposes deep financial risk analysis endpoints for loan applicants.

Port: 8002 (separate from main API on 8000 and profile agent on 8001)
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.agents.financial_risk_agent import FinancialRiskAnalysisAgent


# ============================================================================
# Pydantic Models for Request/Response
# ============================================================================


class DTIAnalysisRequest(BaseModel):
    """Request model for DTI analysis"""

    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate in %")


class CreditRiskRequest(BaseModel):
    """Request model for credit risk assessment"""

    credit_score: int = Field(..., ge=300, le=900, description="Credit score (300-900)")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate in %")


class LoanAmountRiskRequest(BaseModel):
    """Request model for loan amount risk evaluation"""

    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    employment_type: str = Field(
        ..., description="Employment type (Salaried, Self-Employed, etc.)"
    )
    location: str = Field(..., description="Location (Urban, Semi-Urban, Rural)")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )


class AnomalyDetectionRequest(BaseModel):
    """Request model for anomaly detection"""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    employment_type: str = Field(
        ..., description="Employment type (Salaried, Self-Employed, etc.)"
    )
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    location: str = Field(..., description="Location (Urban, Semi-Urban, Rural)")
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate in %")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )


class FinancialRiskSummaryRequest(BaseModel):
    """Request model for complete financial risk analysis"""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    employment_type: str = Field(
        ..., description="Employment type (Salaried, Self-Employed, etc.)"
    )
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    location: str = Field(..., description="Location (Urban, Semi-Urban, Rural)")
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate in %")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )


# ============================================================================
# FastAPI Application Setup
# ============================================================================

app = FastAPI(
    title="Financial Risk Analysis MCP Server (RiskRulesDB)",
    description="MCP Server for comprehensive financial risk analysis using Claude AI",
    version="1.0.0",
)

# Enable CORS for AI integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent
risk_agent = FinancialRiskAnalysisAgent()


# ============================================================================
# Health Check Endpoint
# ============================================================================


@app.get("/health")
async def health_check():
    """Health check endpoint for MCP server"""
    return {
        "status": "ok",
        "service": "Financial Risk Analysis MCP Server (RiskRulesDB)",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    }


# ============================================================================
# MCP Tool Endpoints - Financial Risk Analysis
# ============================================================================


@app.post("/mcp/tools/analyze-dti")
async def analyze_dti(request: DTIAnalysisRequest):
    """
    MCP Tool: Analyze Debt-to-Income Ratio

    Performs comprehensive DTI analysis with risk classification.

    **Output:**
    - DTI ratio (percentage)
    - Risk score (0-100)
    - Risk level (Minimal, Low, Medium, High, Critical)
    - Detailed factors breakdown
    - Actionable recommendation

    **Use Case:** Assess debt burden and repayment capacity
    """
    try:
        result = risk_agent.analyze_debt_to_income(
            monthly_income=request.monthly_income,
            existing_liabilities=request.existing_liabilities,
            loan_amount=request.loan_amount,
            tenure_months=request.tenure_months,
            interest_rate=request.interest_rate,
        )
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "analyze-dti"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"DTI Analysis Error: {str(e)}")


@app.post("/mcp/tools/assess-credit-risk")
async def assess_credit_risk(request: CreditRiskRequest):
    """
    MCP Tool: Assess Credit Score Risk Level

    Evaluates credit score risk with historical context and default probability.

    **Output:**
    - Credit risk score (0-100)
    - Risk level (Minimal, Low, Medium, High, Critical)
    - Credit score category (Excellent, Good, Fair, Poor)
    - Credit trend (Improving, Stable, Declining)
    - Historical default probability
    - Risk interpretation and recommendation

    **Use Case:** Evaluate creditworthiness and default risk
    """
    try:
        result = risk_agent.assess_credit_score_risk(
            credit_score=request.credit_score,
            existing_liabilities=request.existing_liabilities,
            monthly_income=request.monthly_income,
            tenure_months=request.tenure_months,
            loan_amount=request.loan_amount,
            interest_rate=request.interest_rate,
        )
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "assess-credit-risk"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Credit Risk Error: {str(e)}")


@app.post("/mcp/tools/evaluate-loan-risk")
async def evaluate_loan_risk(request: LoanAmountRiskRequest):
    """
    MCP Tool: Evaluate Loan Amount Risk

    Assesses loan amount feasibility based on income, employment, location, and age.

    **Output:**
    - Loan-to-Income (LTI) ratio and percentage
    - Risk score (0-100)
    - Risk level (Minimal, Low, Medium, High, Critical)
    - Affordability factors (employment, location, age weights)
    - Loan sustainability factor
    - Recommendation for loan adjustment

    **Use Case:** Determine if loan amount is sustainable for applicant
    """
    try:
        result = risk_agent.evaluate_loan_amount_risk(
            loan_amount=request.loan_amount,
            monthly_income=request.monthly_income,
            employment_type=request.employment_type,
            location=request.location,
            age=request.age,
            existing_liabilities=request.existing_liabilities,
        )
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "evaluate-loan-risk"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Loan Risk Error: {str(e)}")


@app.post("/mcp/tools/detect-anomalies")
async def detect_anomalies(request: AnomalyDetectionRequest):
    """
    MCP Tool: Detect Profile Anomalies

    Identifies inconsistencies and unusual patterns in applicant profiles.

    **Detected Anomalies:**
    - Extreme loan-to-income ratios
    - Very low credit scores
    - High existing debt
    - Age-loan amount mismatches
    - Elderly applicants with long tenures
    - Self-employed with poor credit
    - Rural location with high loans
    - Unusual interest rates
    - Income below eligibility threshold
    - Age-tenure inconsistencies

    **Output:**
    - Anomaly count
    - Anomaly risk score (0-100)
    - Anomaly risk level
    - Detailed anomaly list (type, description, value, threshold, severity)
    - Risk flags (for rule engine)
    - Comprehensive reasoning

    **Use Case:** Flag suspicious or risky profiles for manual review
    """
    try:
        result = risk_agent.detect_anomalies(request.dict())
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "detect-anomalies"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Anomaly Detection Error: {str(e)}")


@app.post("/mcp/tools/financial-risk-summary")
async def financial_risk_summary(request: FinancialRiskSummaryRequest):
    """
    MCP Tool: Complete Financial Risk Analysis Summary

    Provides comprehensive financial risk assessment combining all analysis dimensions.

    **Output:**
    - DTI analysis (with risk level)
    - Credit score risk assessment
    - Loan amount risk evaluation
    - Anomaly detection results
    - Combined financial risk score (0-100)
    - Overall risk level (Minimal, Low, Medium, High, Critical)
    - Comprehensive reasoning points
    - Final lending recommendation (APPROVE, CONDITIONAL, REJECTION, etc.)

    **Risk Weighting:**
    - DTI Analysis: 35%
    - Credit Score Risk: 30%
    - Loan Amount Risk: 25%
    - Anomaly Detection: 10%

    **Use Case:** Get complete financial risk profile for lending decision
    """
    try:
        result = risk_agent.generate_risk_analysis_summary(request.dict())
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "financial-risk-summary"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Financial Risk Summary Error: {str(e)}"
        )


# ============================================================================
# Root Endpoint with Tool Definitions
# ============================================================================


@app.get("/")
async def root():
    """Root endpoint showing available MCP tools"""
    return {
        "service": "Financial Risk Analysis MCP Server (RiskRulesDB)",
        "version": "1.0.0",
        "description": "MCP Server for comprehensive financial risk analysis",
        "tools": [
            {
                "name": "analyze-dti",
                "description": "Analyze Debt-to-Income ratio with risk classification",
                "endpoint": "POST /mcp/tools/analyze-dti",
                "output": "DTI Risk Analysis",
            },
            {
                "name": "assess-credit-risk",
                "description": "Assess credit score risk level and default probability",
                "endpoint": "POST /mcp/tools/assess-credit-risk",
                "output": "Credit Risk Assessment",
            },
            {
                "name": "evaluate-loan-risk",
                "description": "Evaluate loan amount risk based on affordability factors",
                "endpoint": "POST /mcp/tools/evaluate-loan-risk",
                "output": "Loan Amount Risk Evaluation",
            },
            {
                "name": "detect-anomalies",
                "description": "Detect profile anomalies and inconsistencies",
                "endpoint": "POST /mcp/tools/detect-anomalies",
                "output": "Anomaly Detection Results",
            },
            {
                "name": "financial-risk-summary",
                "description": "Complete financial risk analysis summary",
                "endpoint": "POST /mcp/tools/financial-risk-summary",
                "output": "Comprehensive Financial Risk Profile",
            },
        ],
        "docs": "http://localhost:8002/docs",
        "redoc": "http://localhost:8002/redoc",
    }


# ============================================================================
# Error Handling
# ============================================================================


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=400,
        content={
            "error": "Validation Error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat(),
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": str(exc),
            "timestamp": datetime.now().isoformat(),
        },
    )


# ============================================================================
# Server Entry Point
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    print("Starting Financial Risk Analysis MCP Server (RiskRulesDB)...")
    print("Running on http://0.0.0.0:8002")
    print("Documentation: http://localhost:8002/docs")

    uvicorn.run(app, host="0.0.0.0", port=8002)
