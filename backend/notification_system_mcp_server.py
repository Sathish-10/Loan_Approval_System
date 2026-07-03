"""
Notification System MCP Server - Compliance & Action Orchestrator

FastAPI-based MCP Server providing compliance and action orchestration tools.
Executes lending decisions and manages notifications, compliance logging, and case tracking.

Port: 8004 (separate from other agents: 8001, 8002, 8003)
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.agents.compliance_orchestrator import ComplianceOrchestrator


# ============================================================================
# Pydantic Models for Request/Response
# ============================================================================


class OrchestrateDecisionRequest(BaseModel):
    """Request model for orchestrating lending decision"""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age")
    monthly_income: float = Field(..., gt=0, description="Monthly income in ₹")
    employment_type: str = Field(..., description="Employment type")
    credit_score: int = Field(..., ge=300, le=900, description="Credit score")
    location: str = Field(..., description="Location")
    loan_amount: float = Field(..., gt=0, description="Loan amount in ₹")
    tenure_months: int = Field(..., gt=0, le=360, description="Loan tenure")
    interest_rate: float = Field(..., gt=0, le=25, description="Interest rate %")
    existing_liabilities: float = Field(
        default=0, ge=0, description="Existing liabilities in ₹"
    )


class CaseStatusRequest(BaseModel):
    """Request model for getting case status"""

    case_id: str = Field(..., description="Case ID to retrieve")


class ListCasesRequest(BaseModel):
    """Request model for listing cases"""

    limit: int = Field(default=10, ge=1, le=100, description="Number of cases")
    action_filter: Optional[str] = Field(
        default=None, description="Filter by action type"
    )


# ============================================================================
# FastAPI Application Setup
# ============================================================================

app = FastAPI(
    title="Notification System MCP Server (Compliance & Action Orchestrator)",
    description="MCP Server for compliance management, action execution, and notifications",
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

# Initialize orchestrator
orchestrator = ComplianceOrchestrator()


# ============================================================================
# Health Check Endpoint
# ============================================================================


@app.get("/health")
async def health_check():
    """Health check endpoint for MCP server"""
    return {
        "status": "ok",
        "service": "Notification System MCP Server (Compliance & Action Orchestrator)",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
    }


# ============================================================================
# MCP Tool Endpoints - Compliance & Action Orchestration
# ============================================================================


@app.post("/mcp/tools/orchestrate-decision")
async def orchestrate_decision(request: OrchestrateDecisionRequest):
    """
    MCP Tool: Orchestrate Lending Decision

    Complete workflow: decision → action → notification → compliance logging.

    **Output:**
    - Action Taken (Approved/Conditional/Review/Rejected)
    - Notifications Sent (to applicant and internal teams)
    - Case ID (for tracking)
    - Timestamp (of action execution)
    - Summary (one-line summary of action)
    - Action Result (detailed result with next steps)
    - Compliance Logged (confirmation)
    - Decision Details (from decision agent)

    **Process:**
    1. Make lending decision
    2. Determine action based on decision
    3. Execute action (approval, rejection, review, etc.)
    4. Generate notifications for applicant and internal teams
    5. Create compliance log entry
    6. Assign case ID for tracking
    7. Return results with next steps

    **Use Case:** Complete loan application workflow end-to-end
    """
    try:
        result = orchestrator.orchestrate_loan_decision(request.dict())
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "orchestrate-decision"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Orchestration Error: {str(e)}"
        )


@app.post("/mcp/tools/get-case-status")
async def get_case_status(request: CaseStatusRequest):
    """
    MCP Tool: Get Case Status

    Retrieve status of a specific case by Case ID.

    **Output:**
    - Case ID
    - Applicant ID
    - Decision (lending decision)
    - Action (action taken)
    - Notifications Sent (count)
    - Timestamp
    - Compliance Status

    **Use Case:** Track specific loan application case status
    """
    try:
        result = orchestrator.get_case_status(request.case_id)
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "get-case-status"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Status Retrieval Error: {str(e)}")


@app.post("/mcp/tools/list-cases")
async def list_cases(request: ListCasesRequest):
    """
    MCP Tool: List Cases

    List recent cases with optional action filtering.

    **Output:**
    - Total Cases (total processed)
    - Filtered Cases (matching filter)
    - Case List (with ID, applicant, decision, action, timestamp)

    **Use Case:** View recent application cases and their status
    """
    try:
        result = orchestrator.list_cases(
            limit=request.limit,
            action_filter=request.action_filter,
        )
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "list-cases"},
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"List Cases Error: {str(e)}")


@app.post("/mcp/tools/get-compliance-report")
async def get_compliance_report(case_id: Optional[str] = None):
    """
    MCP Tool: Get Compliance Report

    Get compliance report for specific case or all cases.

    **Output:**
    - Compliance Log (all compliance entries)
    - Actions Summary (approved, rejected, under review counts)
    - Timestamp

    **Use Case:** Compliance audit, case review, regulatory reporting
    """
    try:
        result = orchestrator.get_compliance_report(case_id=case_id)
        return JSONResponse(
            content=result,
            status_code=200,
            headers={"X-Tool": "get-compliance-report"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Compliance Report Error: {str(e)}"
        )


# ============================================================================
# Root Endpoint with Tool Definitions
# ============================================================================


@app.get("/")
async def root():
    """Root endpoint showing available MCP tools"""
    return {
        "service": "Notification System MCP Server (Compliance & Action Orchestrator)",
        "version": "1.0.0",
        "description": "MCP Server for compliance management and action execution",
        "tools": [
            {
                "name": "orchestrate-decision",
                "description": "Complete workflow: decision → action → notification → compliance",
                "endpoint": "POST /mcp/tools/orchestrate-decision",
                "output": "Action Taken, Notifications, Case ID, Timestamp, Summary",
            },
            {
                "name": "get-case-status",
                "description": "Get status of a specific case by Case ID",
                "endpoint": "POST /mcp/tools/get-case-status",
                "output": "Case Status with Decision and Action",
            },
            {
                "name": "list-cases",
                "description": "List recent cases with optional filtering",
                "endpoint": "POST /mcp/tools/list-cases",
                "output": "Case List with Summary",
            },
            {
                "name": "get-compliance-report",
                "description": "Get compliance report for case or all cases",
                "endpoint": "POST /mcp/tools/get-compliance-report",
                "output": "Compliance Log and Actions Summary",
            },
        ],
        "docs": "http://localhost:8004/docs",
        "redoc": "http://localhost:8004/redoc",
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

    print("Starting Notification System MCP Server (Compliance & Action Orchestrator)...")
    print("Running on http://0.0.0.0:8004")
    print("Documentation: http://localhost:8004/docs")

    uvicorn.run(app, host="0.0.0.0", port=8004)
