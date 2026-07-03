"""
Unit tests for FastAPI backend.

Run with: pytest backend/test_api.py -v
"""

import sys
from pathlib import Path
from datetime import date, time, datetime

import pytest
from fastapi.testclient import TestClient

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.api import app, applications_db
from backend.schemas import (
    LoanApplicationRequest,
    EmploymentType,
    LocationType,
    ApprovalStatus,
)

client = TestClient(app)

# ============================================================================
# FIXTURES
# ============================================================================


@pytest.fixture
def valid_application():
    """Valid loan application data"""
    return {
        "applicant_id": "TEST001",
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


@pytest.fixture
def low_credit_score_app():
    """Application with low credit score"""
    return {
        "applicant_id": "TEST_LOW_CREDIT",
        "age": 35,
        "monthly_income": 75000,
        "employment_type": "Salaried",
        "credit_score": 450,  # Below minimum
        "existing_liabilities": 500000,
        "location": "Urban",
        "loan_amount": 500000,
        "tenure_months": 60,
        "interest_rate": 8.5,
        "application_date": "2026-07-01",
        "application_time": "10:30:00"
    }


@pytest.fixture
def high_dti_app():
    """Application with high debt-to-income ratio"""
    return {
        "applicant_id": "TEST_HIGH_DTI",
        "age": 35,
        "monthly_income": 30000,  # Low income
        "employment_type": "Salaried",
        "credit_score": 700,
        "existing_liabilities": 1000000,  # High liabilities
        "location": "Urban",
        "loan_amount": 1000000,  # Large loan
        "tenure_months": 60,
        "interest_rate": 8.5,
        "application_date": "2026-07-01",
        "application_time": "10:30:00"
    }


@pytest.fixture(autouse=True)
def clear_db():
    """Clear database before each test"""
    applications_db.clear()
    yield
    applications_db.clear()


# ============================================================================
# HEALTH CHECK TESTS
# ============================================================================


class TestHealthCheck:
    """Test health check endpoint"""

    def test_health_check_success(self):
        """Test health check returns ok"""
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["version"] == "1.0.0"


# ============================================================================
# APPLICATION CREATION TESTS
# ============================================================================


class TestCreateApplication:
    """Test application creation"""

    def test_create_valid_application(self, valid_application):
        """Test creating a valid application"""
        response = client.post("/api/applications", json=valid_application)

        assert response.status_code == 201
        assert response.json()["success"] is True

        data = response.json()["data"]
        assert data["applicant_id"] == valid_application["applicant_id"]
        assert data["age"] == valid_application["age"]
        assert data["monthly_income"] == valid_application["monthly_income"]

        # Check calculated fields
        assert "metrics" in data
        assert "approval_decision" in data
        assert data["metrics"]["monthly_emi"] > 0
        assert data["metrics"]["debt_to_income_ratio"] > 0
        assert data["metrics"]["loan_to_income_ratio"] > 0

    def test_create_duplicate_applicant_id(self, valid_application):
        """Test creating application with duplicate applicant ID"""
        # Create first application
        client.post("/api/applications", json=valid_application)

        # Try to create duplicate
        response = client.post("/api/applications", json=valid_application)

        assert response.status_code == 409
        assert response.json()["success"] is False
        assert "DUPLICATE_ERROR" in response.json()["error"]["code"]

    def test_create_with_invalid_credit_score(self, valid_application):
        """Test creating application with invalid credit score"""
        valid_application["credit_score"] = 250  # Below minimum

        response = client.post("/api/applications", json=valid_application)

        assert response.status_code == 400
        assert response.json()["success"] is False

    def test_create_with_invalid_age(self, valid_application):
        """Test creating application with invalid age"""
        valid_application["age"] = 150  # Above maximum

        response = client.post("/api/applications", json=valid_application)

        assert response.status_code == 400

    def test_create_with_zero_income(self, valid_application):
        """Test creating application with zero income"""
        valid_application["monthly_income"] = 0

        response = client.post("/api/applications", json=valid_application)

        assert response.status_code == 400

    def test_create_with_low_credit_score_ineligible(self, low_credit_score_app):
        """Test that application with low credit score is marked ineligible"""
        response = client.post("/api/applications", json=low_credit_score_app)

        assert response.status_code == 201
        data = response.json()["data"]
        assert data["approval_decision"]["is_eligible"] is False
        assert data["approval_decision"]["status"] == "Ineligible"

    def test_eми_calculation(self, valid_application):
        """Test EMI calculation accuracy"""
        response = client.post("/api/applications", json=valid_application)

        data = response.json()["data"]
        emi = data["metrics"]["monthly_emi"]

        # Expected EMI for 500000 at 8.5% for 60 months
        # Using formula: P * r / (1 - (1 + r)^-n)
        # Monthly rate: 8.5 / 12 / 100 = 0.00708333
        # EMI ≈ 10224.50
        assert 10200 < emi < 10250


# ============================================================================
# RETRIEVAL TESTS
# ============================================================================


class TestGetApplication:
    """Test application retrieval"""

    def test_get_existing_application(self, valid_application):
        """Test retrieving an existing application"""
        # Create application
        client.post("/api/applications", json=valid_application)

        # Retrieve it
        response = client.get(f"/api/applications/{valid_application['applicant_id']}")

        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["data"]["applicant_id"] == valid_application["applicant_id"]

    def test_get_nonexistent_application(self):
        """Test retrieving non-existent application"""
        response = client.get("/api/applications/NONEXISTENT")

        assert response.status_code == 404
        assert response.json()["success"] is False
        assert "NOT_FOUND" in response.json()["error"]["code"]


# ============================================================================
# LIST TESTS
# ============================================================================


class TestListApplications:
    """Test application listing"""

    def test_list_empty(self):
        """Test listing when no applications exist"""
        response = client.get("/api/applications")

        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total"] == 0
        assert len(data["data"]) == 0

    def test_list_with_applications(self, valid_application):
        """Test listing applications"""
        # Create multiple applications
        for i in range(3):
            app = valid_application.copy()
            app["applicant_id"] = f"TEST{i:03d}"
            client.post("/api/applications", json=app)

        response = client.get("/api/applications")

        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total"] == 3
        assert len(data["data"]) == 3

    def test_list_with_pagination(self, valid_application):
        """Test list pagination"""
        # Create 15 applications
        for i in range(15):
            app = valid_application.copy()
            app["applicant_id"] = f"TEST{i:03d}"
            client.post("/api/applications", json=app)

        # Get first page (limit 10)
        response = client.get("/api/applications?skip=0&limit=10")
        data = response.json()["data"]
        assert data["total"] == 15
        assert len(data["data"]) == 10

        # Get second page
        response = client.get("/api/applications?skip=10&limit=10")
        data = response.json()["data"]
        assert len(data["data"]) == 5

    def test_list_with_employment_filter(self, valid_application):
        """Test filtering by employment type"""
        # Create applications with different employment types
        for emp_type in ["Salaried", "Self-Employed", "Freelancer"]:
            app = valid_application.copy()
            app["applicant_id"] = f"TEST_{emp_type}"
            app["employment_type"] = emp_type
            client.post("/api/applications", json=app)

        # Filter for Salaried only
        response = client.get("/api/applications?employment_type=Salaried")
        data = response.json()["data"]
        assert data["total"] == 1
        assert data["data"][0]["employment_type"] == "Salaried"

    def test_list_with_credit_score_filter(self, valid_application):
        """Test filtering by credit score"""
        # Create applications with different credit scores
        for score in [700, 750, 650]:
            app = valid_application.copy()
            app["applicant_id"] = f"TEST_CS{score}"
            app["credit_score"] = score
            client.post("/api/applications", json=app)

        # Filter for score >= 700
        response = client.get("/api/applications?min_credit_score=700")
        data = response.json()["data"]
        assert data["total"] == 2


# ============================================================================
# UPDATE TESTS
# ============================================================================


class TestUpdateApplication:
    """Test application updates"""

    def test_update_existing_application(self, valid_application):
        """Test updating an existing application"""
        # Create application
        client.post("/api/applications", json=valid_application)

        # Update it
        updated_app = valid_application.copy()
        updated_app["monthly_income"] = 100000

        response = client.put(
            f"/api/applications/{valid_application['applicant_id']}",
            json=updated_app
        )

        assert response.status_code == 200
        assert response.json()["success"] is True
        assert response.json()["data"]["monthly_income"] == 100000

    def test_update_nonexistent_application(self, valid_application):
        """Test updating non-existent application"""
        response = client.put(
            "/api/applications/NONEXISTENT",
            json=valid_application
        )

        assert response.status_code == 404


# ============================================================================
# DELETE TESTS
# ============================================================================


class TestDeleteApplication:
    """Test application deletion"""

    def test_delete_existing_application(self, valid_application):
        """Test deleting an existing application"""
        # Create application
        client.post("/api/applications", json=valid_application)

        # Delete it
        response = client.delete(f"/api/applications/{valid_application['applicant_id']}")

        assert response.status_code == 204

        # Verify it's gone
        response = client.get(f"/api/applications/{valid_application['applicant_id']}")
        assert response.status_code == 404

    def test_delete_nonexistent_application(self):
        """Test deleting non-existent application"""
        response = client.delete("/api/applications/NONEXISTENT")

        assert response.status_code == 404


# ============================================================================
# PREDICTION TESTS
# ============================================================================


class TestPrediction:
    """Test approval prediction"""

    def test_predict_valid_application(self, valid_application):
        """Test predicting approval for valid application"""
        response = client.post("/api/applications/predict", json=valid_application)

        assert response.status_code == 200
        data = response.json()["data"]
        assert "status" in data
        assert "score" in data
        assert "recommendation" in data

    def test_predict_does_not_save(self, valid_application):
        """Test that predict does not save to database"""
        client.post("/api/applications/predict", json=valid_application)

        # Check that it wasn't saved
        response = client.get(f"/api/applications/{valid_application['applicant_id']}")
        assert response.status_code == 404


# ============================================================================
# ANALYTICS TESTS
# ============================================================================


class TestAnalytics:
    """Test analytics endpoints"""

    def test_analytics_empty(self):
        """Test analytics when no applications exist"""
        response = client.get("/api/applications/stats/summary")

        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total_applications"] == 0
        assert data["approval_rate"] == 0

    def test_analytics_with_data(self, valid_application):
        """Test analytics with applications"""
        # Create applications
        for i in range(5):
            app = valid_application.copy()
            app["applicant_id"] = f"TEST{i:03d}"
            client.post("/api/applications", json=app)

        response = client.get("/api/applications/stats/summary")

        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total_applications"] == 5
        assert data["avg_credit_score"] > 0
        assert data["total_loan_volume"] > 0
        assert 0 <= data["approval_rate"] <= 100


# ============================================================================
# ROOT ENDPOINT TESTS
# ============================================================================


class TestRoot:
    """Test root endpoint"""

    def test_root_endpoint(self):
        """Test root endpoint returns API info"""
        response = client.get("/")

        assert response.status_code == 200
        assert "message" in response.json()
        assert "version" in response.json()
        assert "docs" in response.json()


# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
