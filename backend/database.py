"""
Database layer for Intelligent Loan Approval System.

This module provides templates and utilities for database integration.
Currently uses in-memory storage (api.py), but can be easily extended
to use PostgreSQL, MongoDB, or other databases.
"""

import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

# Database URL (configure via environment variable)
# MySQL format: mysql+pymysql://user:password@localhost:3306/database_name
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db"
)

# SQLAlchemy configuration
engine = None
SessionLocal = None

# ============================================================================
# ORM MODELS (SQLAlchemy)
# ============================================================================

Base = declarative_base()


class LoanApplicationModel(Base):
    """SQLAlchemy ORM model for loan applications"""

    __tablename__ = "loan_applications"

    # Primary Key
    id = Column(String(50), primary_key=True, index=True)

    # Applicant Information
    applicant_id = Column(String(50), unique=True, index=True, nullable=False)
    age = Column(Integer, nullable=False)
    monthly_income = Column(Float, nullable=False)
    employment_type = Column(String(50), nullable=False)

    # Credit & Financial
    credit_score = Column(Integer, nullable=False)
    existing_liabilities = Column(Float, nullable=False)
    location = Column(String(50), nullable=False)

    # Loan Details
    loan_amount = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)
    interest_rate = Column(Float, nullable=False)

    # Application Metadata
    application_date = Column(String(10), nullable=False)
    application_time = Column(String(8), nullable=False)

    # Calculated Fields
    monthly_emi = Column(Float, nullable=False)
    debt_to_income_ratio = Column(Float, nullable=False)
    loan_to_income_ratio = Column(Float, nullable=False)
    credit_score_category = Column(String(20), nullable=False)

    # Approval Information
    approval_status = Column(String(30), nullable=False)
    approval_score = Column(Float, nullable=False)
    approval_recommendation = Column(String(200), nullable=False)
    is_eligible = Column(Integer, nullable=False)  # Boolean
    approval_confidence = Column(Float, nullable=False)
    ineligibility_reasons = Column(String(500), nullable=True)  # JSON string

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        """Convert ORM model to dictionary"""
        return {
            'id': self.id,
            'applicant_id': self.applicant_id,
            'age': self.age,
            'monthly_income': self.monthly_income,
            'employment_type': self.employment_type,
            'credit_score': self.credit_score,
            'existing_liabilities': self.existing_liabilities,
            'location': self.location,
            'loan_amount': self.loan_amount,
            'tenure_months': self.tenure_months,
            'interest_rate': self.interest_rate,
            'application_date': self.application_date,
            'application_time': self.application_time,
            'monthly_emi': self.monthly_emi,
            'debt_to_income_ratio': self.debt_to_income_ratio,
            'loan_to_income_ratio': self.loan_to_income_ratio,
            'credit_score_category': self.credit_score_category,
            'approval_status': self.approval_status,
            'approval_score': self.approval_score,
            'approval_recommendation': self.approval_recommendation,
            'is_eligible': bool(self.is_eligible),
            'approval_confidence': self.approval_confidence,
            'ineligibility_reasons': self.ineligibility_reasons,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create ORM model from dictionary"""
        return cls(**{
            k: v for k, v in data.items()
            if hasattr(cls, k) and k not in ('created_at', 'updated_at')
        })


# ============================================================================
# DATABASE INITIALIZATION
# ============================================================================


def init_db():
    """
    Initialize database connection and create tables.

    Call this once at application startup.
    """
    global engine, SessionLocal

    try:
        # Create engine with MySQL-specific settings
        engine = create_engine(
            DATABASE_URL,
            echo=False,  # Set to True for SQL debugging
            pool_size=10,  # Connection pool size for MySQL
            max_overflow=20,  # Max overflow connections
            pool_pre_ping=True,  # Test connections before using them
            connect_args={
                "charset": "utf8mb4",  # UTF-8 support
            },
        )

        # Create session factory
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        # Create tables
        Base.metadata.create_all(bind=engine)

        logger.info("Database initialized successfully")
        return True

    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        return False


def get_db() -> Session:
    """
    Get database session (dependency injection for FastAPI).

    Usage in FastAPI:
        @app.get("/applications")
        async def list_applications(db: Session = Depends(get_db)):
            return db.query(LoanApplicationModel).all()
    """
    if SessionLocal is None:
        init_db()

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================================================
# CRUD OPERATIONS (TEMPLATES)
# ============================================================================


class ApplicationRepository:
    """Repository pattern for loan application database operations"""

    @staticmethod
    def create(db: Session, app_data: Dict[str, Any]) -> LoanApplicationModel:
        """Create a new application record"""
        app_model = LoanApplicationModel.from_dict(app_data)
        db.add(app_model)
        db.commit()
        db.refresh(app_model)
        logger.info(f"Application created: {app_model.applicant_id}")
        return app_model

    @staticmethod
    def get_by_id(db: Session, applicant_id: str) -> Optional[LoanApplicationModel]:
        """Get application by applicant ID"""
        return db.query(LoanApplicationModel).filter(
            LoanApplicationModel.applicant_id == applicant_id
        ).first()

    @staticmethod
    def list_all(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        filters: Dict[str, Any] = None,
    ) -> tuple[List[LoanApplicationModel], int]:
        """
        List applications with pagination and optional filters.

        Args:
            db: Database session
            skip: Number of records to skip
            limit: Number of records to return
            filters: Dictionary of filter criteria

        Returns:
            Tuple of (applications list, total count)
        """
        query = db.query(LoanApplicationModel)

        if filters:
            if 'employment_type' in filters:
                query = query.filter(
                    LoanApplicationModel.employment_type == filters['employment_type']
                )
            if 'location' in filters:
                query = query.filter(
                    LoanApplicationModel.location == filters['location']
                )
            if 'min_credit_score' in filters:
                query = query.filter(
                    LoanApplicationModel.credit_score >= filters['min_credit_score']
                )
            if 'status' in filters:
                query = query.filter(
                    LoanApplicationModel.approval_status == filters['status']
                )

        total = query.count()
        applications = query.offset(skip).limit(limit).all()

        return applications, total

    @staticmethod
    def update(
        db: Session,
        applicant_id: str,
        app_data: Dict[str, Any],
    ) -> Optional[LoanApplicationModel]:
        """Update an application record"""
        app_model = ApplicationRepository.get_by_id(db, applicant_id)

        if not app_model:
            return None

        for key, value in app_data.items():
            if hasattr(app_model, key) and key not in ('created_at', 'id'):
                setattr(app_model, key, value)

        app_model.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(app_model)

        logger.info(f"Application updated: {applicant_id}")
        return app_model

    @staticmethod
    def delete(db: Session, applicant_id: str) -> bool:
        """Delete an application record"""
        app_model = ApplicationRepository.get_by_id(db, applicant_id)

        if not app_model:
            return False

        db.delete(app_model)
        db.commit()

        logger.info(f"Application deleted: {applicant_id}")
        return True

    @staticmethod
    def get_stats(db: Session) -> Dict[str, Any]:
        """Get aggregated statistics"""
        total = db.query(LoanApplicationModel).count()

        if total == 0:
            return {
                'total_applications': 0,
                'avg_credit_score': 0,
                'avg_income': 0,
                'avg_loan_amount': 0,
                'avg_debt_to_income_ratio': 0,
                'total_loan_volume': 0,
                'approval_rate': 0,
            }

        apps = db.query(LoanApplicationModel).all()

        approved_count = sum(
            1 for app in apps
            if app.approval_status == 'Approved'
        )

        return {
            'total_applications': total,
            'avg_credit_score': sum(app.credit_score for app in apps) / total,
            'avg_income': sum(app.monthly_income for app in apps) / total,
            'avg_loan_amount': sum(app.loan_amount for app in apps) / total,
            'avg_debt_to_income_ratio': sum(
                app.debt_to_income_ratio for app in apps
            ) / total,
            'total_loan_volume': sum(app.loan_amount for app in apps),
            'approval_rate': (approved_count / total) * 100,
        }


# ============================================================================
# MIGRATION HELPERS
# ============================================================================


def create_all_tables():
    """Create all database tables"""
    if engine is None:
        init_db()
    Base.metadata.create_all(bind=engine)
    logger.info("All tables created")


def drop_all_tables():
    """Drop all database tables (DANGEROUS - use for testing only)"""
    if engine is None:
        init_db()
    Base.metadata.drop_all(bind=engine)
    logger.warning("All tables dropped")


def migrate_to_db(applications: Dict[str, Dict[str, Any]]):
    """
    Migrate in-memory applications to database.

    Useful for migrating from session state to persistent storage.

    Args:
        applications: Dictionary of applications from session state
    """
    if SessionLocal is None:
        init_db()

    db = SessionLocal()
    try:
        for app_id, app_data in applications.items():
            existing = ApplicationRepository.get_by_id(db, app_data['applicant_id'])

            if not existing:
                app_data['id'] = app_id
                ApplicationRepository.create(db, app_data)

        logger.info(f"Migrated {len(applications)} applications to database")

    except Exception as e:
        logger.error(f"Migration failed: {str(e)}")
        db.rollback()

    finally:
        db.close()


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

"""
Example: Using database in FastAPI

from fastapi import Depends
from sqlalchemy.orm import Session

@app.post("/api/applications")
async def create_application(
    request: LoanApplicationRequest,
    db: Session = Depends(get_db)
):
    app_data = {
        'id': request.applicant_id,
        'applicant_id': request.applicant_id,
        ...
    }
    app = ApplicationRepository.create(db, app_data)
    return app.to_dict()


@app.get("/api/applications")
async def list_applications(
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    apps, total = ApplicationRepository.list_all(
        db, skip=skip, limit=limit
    )
    return {
        'total': total,
        'skip': skip,
        'limit': limit,
        'data': [app.to_dict() for app in apps]
    }
"""
