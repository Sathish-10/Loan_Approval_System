"""
FastAPI Application with Database Persistence
Integrates loan application processing with MySQL database storage
"""

import os
import sys
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException, status, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
import uvicorn

sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.schemas import LoanApplicationRequest
from backend.services.loan_processor import LoanProcessorService
from backend.database import (
    init_db,
    get_db,
    ApplicationRepository,
    LoanApplicationModel,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Intelligent Loan Approval System",
    description="Fast loan approval with persistent database storage",
    version="5.0.0-db",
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


# ============================================================================
# STARTUP & SHUTDOWN EVENTS
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup"""
    logger.info("Initializing database...")
    success = init_db()
    if success:
        logger.info("✅ Database initialized successfully")
    else:
        logger.error("❌ Database initialization failed")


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
        "version": "5.0.0-db",
        "database": "enabled",
        "timestamp": datetime.utcnow().isoformat(),
    }


# ============================================================================
# LOAN APPLICATION ENDPOINTS
# ============================================================================

@app.post("/api/applications")
async def create_loan_application(
    request: LoanApplicationRequest,
    db: Session = Depends(get_db),
):
    """
    Create and process a new loan application.

    Stores result in database for persistent record.

    Returns:
    - applicant_id: Unique identifier
    - approval_decision: Status, score, confidence
    - metrics: Financial calculations
    - database_id: Record ID in database
    - stored_at: Timestamp of storage
    """
    # Check for duplicate in database
    existing = ApplicationRepository.get_by_id(db, request.applicant_id)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "code": "DUPLICATE_APPLICATION",
                "message": f"Applicant ID '{request.applicant_id}' already exists in database",
            },
        )

    try:
        start_time = datetime.utcnow()

        # Process application using service
        response = await loan_processor.process_application(request)

        # Prepare database record
        db_record = {
            "id": request.applicant_id,
            "applicant_id": request.applicant_id,
            "age": request.age,
            "monthly_income": request.monthly_income,
            "employment_type": request.employment_type.value,
            "credit_score": request.credit_score,
            "existing_liabilities": request.existing_liabilities,
            "location": request.location.value,
            "loan_amount": request.loan_amount,
            "tenure_months": request.tenure_months,
            "interest_rate": request.interest_rate,
            "application_date": datetime.now().strftime("%Y-%m-%d"),
            "application_time": datetime.now().strftime("%H:%M:%S"),
            "monthly_emi": response["metrics"]["monthly_emi"],
            "debt_to_income_ratio": response["metrics"]["debt_to_income_ratio"],
            "loan_to_income_ratio": response["metrics"]["loan_to_income_ratio"],
            "credit_score_category": response["metrics"]["credit_score_category"],
            "approval_status": response["approval_decision"]["status"],
            "approval_score": response["approval_decision"]["score"],
            "approval_recommendation": response["approval_decision"]["recommendation"],
            "is_eligible": 1 if response["approval_decision"]["is_eligible"] else 0,
            "approval_confidence": response["approval_decision"]["confidence"],
            "ineligibility_reasons": "",
        }

        # Store in database
        db_app = ApplicationRepository.create(db, db_record)

        # Add database info to response
        response["database"] = {
            "id": db_app.id,
            "stored_at": db_app.created_at.isoformat(),
            "persisted": True,
        }

        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        response["processing_time_ms"] = round(processing_time, 0)

        logger.info(
            f"Application processed and stored: {request.applicant_id} "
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
async def get_loan_application(
    applicant_id: str,
    db: Session = Depends(get_db),
):
    """Get previously processed loan application details from database"""
    app = ApplicationRepository.get_by_id(db, applicant_id)

    if not app:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "NOT_FOUND",
                "message": f"Application '{applicant_id}' not found in database",
            },
        )

    return {
        "success": True,
        "data": app.to_dict(),
    }


@app.get("/api/applications")
async def list_loan_applications(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    employment_type: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """
    List all loan applications from database with filtering and pagination.

    Query Parameters:
    - skip: Number of records to skip (default: 0)
    - limit: Number of records to return (default: 10, max: 100)
    - status: Filter by approval status (Approved, Rejected, etc.)
    - employment_type: Filter by employment type
    - location: Filter by location
    """
    filters = {}
    if status:
        filters['status'] = status
    if employment_type:
        filters['employment_type'] = employment_type
    if location:
        filters['location'] = location

    try:
        applications, total = ApplicationRepository.list_all(
            db,
            skip=skip,
            limit=limit,
            filters=filters if filters else None,
        )

        return {
            "success": True,
            "total": total,
            "skip": skip,
            "limit": limit,
            "count": len(applications),
            "data": [app.to_dict() for app in applications],
        }

    except Exception as e:
        logger.error(f"Error listing applications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "QUERY_ERROR",
                "message": str(e),
            },
        )


@app.put("/api/applications/{applicant_id}")
async def update_loan_application(
    applicant_id: str,
    update_data: Dict[str, Any],
    db: Session = Depends(get_db),
):
    """Update an existing loan application record"""
    try:
        app = ApplicationRepository.update(db, applicant_id, update_data)

        if not app:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "NOT_FOUND",
                    "message": f"Application '{applicant_id}' not found",
                },
            )

        logger.info(f"Application updated: {applicant_id}")

        return {
            "success": True,
            "data": app.to_dict(),
        }

    except Exception as e:
        logger.error(f"Error updating application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "UPDATE_ERROR",
                "message": str(e),
            },
        )


@app.delete("/api/applications/{applicant_id}")
async def delete_loan_application(
    applicant_id: str,
    db: Session = Depends(get_db),
):
    """Delete a loan application record"""
    try:
        success = ApplicationRepository.delete(db, applicant_id)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": "NOT_FOUND",
                    "message": f"Application '{applicant_id}' not found",
                },
            )

        logger.info(f"Application deleted: {applicant_id}")

        return {
            "success": True,
            "message": f"Application '{applicant_id}' deleted successfully",
        }

    except Exception as e:
        logger.error(f"Error deleting application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "DELETE_ERROR",
                "message": str(e),
            },
        )


# ============================================================================
# STATISTICS & ANALYTICS ENDPOINTS
# ============================================================================

@app.get("/api/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get application statistics from database"""
    try:
        stats = ApplicationRepository.get_stats(db)
        return {
            "success": True,
            "data": stats,
        }
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "STATS_ERROR",
                "message": str(e),
            },
        )


@app.get("/api/analytics/approval-rate")
async def get_approval_rate(db: Session = Depends(get_db)):
    """Get approval rate analytics"""
    try:
        total = db.query(LoanApplicationModel).count()

        if total == 0:
            return {
                "success": True,
                "data": {
                    "total": 0,
                    "approved": 0,
                    "rejected": 0,
                    "conditional": 0,
                    "approval_rate": 0,
                },
            }

        approved = db.query(LoanApplicationModel).filter(
            LoanApplicationModel.approval_status == "Approved"
        ).count()

        rejected = db.query(LoanApplicationModel).filter(
            LoanApplicationModel.approval_status == "Rejected"
        ).count()

        conditional = total - approved - rejected

        return {
            "success": True,
            "data": {
                "total": total,
                "approved": approved,
                "rejected": rejected,
                "conditional": conditional,
                "approval_rate": round((approved / total * 100), 2),
            },
        }

    except Exception as e:
        logger.error(f"Error getting approval rate: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": "ANALYTICS_ERROR",
                "message": str(e),
            },
        )


# ============================================================================
# STARTUP
# ============================================================================

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    logger.info("=" * 60)
    logger.info("Intelligent Loan Approval System v5.0.0 (Database)")
    logger.info("Decision Engine: Rule-based (< 5 seconds)")
    logger.info("Storage: MySQL Database (Persistent)")
    logger.info("=" * 60)

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
    )
