"""
Main FastAPI Application
Optimized loan approval system with fast decision engine
Target response time: < 20 seconds
"""

import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any
from pathlib import Path

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import uvicorn

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.schemas import LoanApplicationRequest
from backend.services.loan_processor import LoanProcessorService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Intelligent Loan Approval System",
    description="Fast loan approval with rule-based decision engine",
    version="4.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
loan_processor = LoanProcessorService()

# In-memory storage for applications
applications_storage: Dict[str, Dict[str, Any]] = {}


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Handle validation errors with detailed feedback"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"][1:]),
            "message": error["msg"],
            "value": error.get("input"),
        })

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Input validation failed",
                "details": errors,
            },
        },
    )


# ============================================================================
# HEALTH CHECK ENDPOINTS
# ============================================================================

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Intelligent Loan Approval System",
        "version": "4.0.0",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/api/stats")
async def get_statistics():
    """Get application statistics"""
    total_apps = len(applications_storage)
    approved = sum(
        1 for app in applications_storage.values()
        if "Approved" in app.get("approval_decision", {}).get("status", "")
    )
    rejected = sum(
        1 for app in applications_storage.values()
        if "Rejected" in app.get("approval_decision", {}).get("status", "")
    )
    conditional = total_apps - approved - rejected

    return {
        "total_applications": total_apps,
        "approved": approved,
        "rejected": rejected,
        "conditional": conditional,
        "approval_rate": round((approved / total_apps * 100), 2) if total_apps > 0 else 0,
    }


# ============================================================================
# LOAN APPLICATION ENDPOINTS
# ============================================================================

@app.post("/api/applications")
async def create_loan_application(request: LoanApplicationRequest):
    """
    Create and process a new loan application.

    Returns:
    - applicant_id: Unique identifier
    - approval_decision: Status, score, confidence
    - metrics: Financial calculations
    - decision_type: FAST (rule-based)
    - processing_time_ms: Time taken
    """
    # Check for duplicate
    if request.applicant_id in applications_storage:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "DUPLICATE_APPLICATION",
                "message": f"Applicant ID '{request.applicant_id}' already exists",
            },
        )

    try:
        start_time = datetime.utcnow()

        # Process application
        response = await loan_processor.process_application(request)

        # Calculate processing time
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        response["processing_time_ms"] = round(processing_time, 0)

        # Store application
        applications_storage[request.applicant_id] = response

        logger.info(
            f"Application processed: {request.applicant_id} "
            f"({response['approval_decision']['status']}) "
            f"in {processing_time:.0f}ms"
        )

        return response

    except Exception as e:
        logger.error(f"Error processing application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "PROCESSING_ERROR",
                "message": str(e),
            },
        )


@app.get("/api/applications/{applicant_id}")
async def get_loan_application(applicant_id: str):
    """Get previously processed loan application details"""
    if applicant_id not in applications_storage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "NOT_FOUND",
                "message": f"Application '{applicant_id}' not found",
            },
        )

    return applications_storage[applicant_id]


@app.get("/api/applications")
async def list_loan_applications(
    status_filter: str = None,
    limit: int = 100,
):
    """List all loan applications with optional filtering"""
    applications = list(applications_storage.values())

    if status_filter:
        applications = [
            app for app in applications
            if app.get("approval_decision", {}).get("status") == status_filter
        ]

    return {
        "total": len(applications),
        "applications": applications[:limit],
    }


# ============================================================================
# STARTUP
# ============================================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    logger.info("=" * 60)
    logger.info("Intelligent Loan Approval System v4.0.0")
    logger.info("Decision Engine: Rule-based (< 5 seconds)")
    logger.info("Target Response Time: < 20 seconds")
    logger.info("=" * 60)

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
    )
