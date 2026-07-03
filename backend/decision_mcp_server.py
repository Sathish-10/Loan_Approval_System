"""
Loan Decision MCP Server - DecisionSynthesis

FastAPI-based MCP Server providing lending decision synthesis tools for Claude AI agents.
Synthesizes decisions from Profile and Financial Risk Analysis agents.

Port: 8003 (separate from profile agent 8001 and risk agent 8002)
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.agents.loan_decision_agent import LoanDecisionAgent


# ============================================================================
# Pydantic Models for Request/Response
# ============================================================================


class MakeLendingDecisionRequest(BaseModel):
    """Request model for lending decision"""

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


class DecisionRationaleRequest(BaseModel):
    """Request model for decision rationale"""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    employment_type: str = Field(...)
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    location: str = Field(...)
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure in months")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate in %")
    existing_liabilities: float = Field(default=0, ge=0, description="Existing liabilities in ₹")


class CompareApplicantsRequest(BaseModel):
    """Request model for comparing multiple applicants"""

    applicants: List[MakeLendingDecisionRequest] = Field(
        ..., description="List of applicants to compare", min_items=2, max_items=100
    )


# ============================================================================
# FastAPI Application Setup
# ============================================================================

app = FastAPI(
    title="Loan Decision MCP Server (DecisionSynthesis)",
    description="MCP Server for comprehensive loan lending decisions using Claude AI",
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
decision_agent = LoanDecisionAgent()


# ============================================================================
# Health Check Endpoint
# ============================================================================


@app.get("/health")
async def health_check():
    """Health check endpoint for MCP server"""
    return {
        "status": "ok",
        "service": "Loan Decision MCP Server (DecisionSynthesis)",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    }


# ============================================================================
# MCP Tool Endpoints - Loan Decision Making
# ============================================================================


@app.post("/mcp/tools/make-decision")
async def make_lending_decision(request: MakeLendingDecisionRequest):
    """
    MCP Tool: Make Lending Decision

    Synthesizes analyses from Profile and Financial Risk agents to make
    comprehensive lending decisions.

    **Output:**
    - Classification (Approve / Conditional / Review / Reject)
    - Combined Risk Score (0-100)
    - Risk Level (Minimal/Low/Medium/High/Critical)
    - Confidence Level (0-1 or 0-100%)
    - Key Decision Factors (with impact and weight)
    - Detailed Explanation
    - Approval Conditions (if applicable)
    - Recommended Loan Amount & Interest Rate
    - Sub-analyses from both agents

    **Decision Logic:**
    - Risk Score <25: APPROVED (very low risk)
    - Risk Score 25-40: APPROVED or CONDITIONAL (low risk)
    - Risk Score 40-55: CONDITIONAL or REVIEW (medium risk)
    - Risk Score 55-70: REVIEW REQUIRED (high risk)
    - Risk Score >70: REJECTED (critical risk)

    **Use Case:** Get final lending decision for an applicant
    """
    try:
        result = decision_agent.make_lending_decision(request.dict())
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "make-decision"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Decision Making Error: {str(e)}")


@app.post("/mcp/tools/decision-rationale")
async def get_decision_rationale(request: DecisionRationaleRequest):
    """
    MCP Tool: Get Decision Rationale

    Provides detailed rationale behind the lending decision with insights
    from both analysis agents.

    **Output:**
    - Final Decision
    - Detailed Rationale (scores, eligibility, confidence)
    - Profile Insights (income, employment, credit, completeness)
    - Financial Insights (DTI, credit risk, loan risk, anomalies)
    - Key Decision Factors
    - Approval Conditions
    - Alternative Recommendations (paths to better outcomes)

    **Use Case:** Explain decision to applicant or for audit/compliance
    """
    try:
        result = decision_agent.get_decision_rationale(request.dict())
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "decision-rationale"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Decision Rationale Error: {str(e)}"
        )


@app.post("/mcp/tools/compare-applicants")
async def compare_applicants(request: CompareApplicantsRequest):
    """
    MCP Tool: Compare Applicants

    Compare multiple applicants for portfolio analysis and relative risk assessment.

    **Output:**
    - Individual decisions for each applicant
    - Portfolio Summary (approved %, rejected %, review %)
    - Statistics (average risk score, confidence, min/max)
    - Portfolio Insights (composition, risk distribution, recommendations)

    **Use Case:** Portfolio analysis, batch processing, comparative lending
    """
    try:
        applicants_list = [app.dict() for app in request.applicants]
        result = decision_agent.compare_applicants(applicants_list)
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "compare-applicants"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Applicant Comparison Error: {str(e)}"
        )


# ============================================================================
# Root Endpoint with Tool Definitions
# ============================================================================


@app.get("/")
async def root():
    """Root endpoint showing available MCP tools"""
    return {
        "service": "Loan Decision MCP Server (DecisionSynthesis)",
        "version": "1.0.0",
        "description": "MCP Server for comprehensive loan lending decisions",
        "tools": [
            {
                "name": "make-decision",
                "description": "Make comprehensive lending decision for an applicant",
                "endpoint": "POST /mcp/tools/make-decision",
                "output": "Lending Decision (Approve/Conditional/Review/Reject)",
            },
            {
                "name": "decision-rationale",
                "description": "Get detailed rationale behind the lending decision",
                "endpoint": "POST /mcp/tools/decision-rationale",
                "output": "Decision Rationale with Insights",
            },
            {
                "name": "compare-applicants",
                "description": "Compare multiple applicants for portfolio analysis",
                "endpoint": "POST /mcp/tools/compare-applicants",
                "output": "Portfolio Comparison and Insights",
            },
        ],
        "docs": "http://localhost:8003/docs",
        "redoc": "http://localhost:8003/redoc",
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

    print("Starting Loan Decision MCP Server (DecisionSynthesis)...")
    print("Running on http://0.0.0.0:8003")
    print("Documentation: http://localhost:8003/docs")

    uvicorn.run(app, host="0.0.0.0", port=8003)
