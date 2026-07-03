"""
Application Configuration
Centralized settings for the Intelligent Loan Approval System
"""

# ============================================================================
# APPLICATION SETTINGS
# ============================================================================

APP_NAME = "Intelligent Loan Approval System"
APP_VERSION = "4.0.0"
APP_ENVIRONMENT = "production"

# ============================================================================
# API CONFIGURATION
# ============================================================================

API_VERSION = "v4"
API_TIMEOUT_SECONDS = 20
TARGET_RESPONSE_TIME_MS = 5000

# ============================================================================
# CREDIT SCORE CONFIGURATION
# ============================================================================

CREDIT_SCORE_RANGES = {
    'Excellent': (750, 900),
    'Good': (700, 749),
    'Fair': (650, 699),
    'Poor': (300, 649),
}

CREDIT_SCORE_RISK_MAPPING = {
    'Excellent': 0.1,
    'Good': 0.25,
    'Fair': 0.45,
    'Poor': 0.7,
}

# ============================================================================
# LOAN ELIGIBILITY CRITERIA
# ============================================================================

ELIGIBILITY_CRITERIA = {
    'min_credit_score': 600,
    'max_debt_to_income_ratio': 0.60,
    'max_loan_to_income_ratio': 6.0,
    'min_age': 18,
    'max_age': 70,
    'min_monthly_income': 15000,
}

# ============================================================================
# RISK SCORING CONFIGURATION
# ============================================================================

RISK_WEIGHTS = {
    'age': 0.15,
    'credit_score': 0.25,
    'debt_to_income_ratio': 0.30,
    'loan_to_income_ratio': 0.20,
    'employment_stability': 0.10,
}

RISK_THRESHOLDS = {
    'approved': 25,
    'approved_medium': 40,
    'conditional_approval': 55,
    'review_required': 70,
    'rejected': 100,
}

# ============================================================================
# EMPLOYMENT CONFIGURATION
# ============================================================================

EMPLOYMENT_RISK_MAPPING = {
    'Salaried': 0.1,
    'Self-Employed': 0.4,
    'Business Owner': 0.35,
    'Freelancer': 0.5,
    'Retired': 0.3,
    'Other': 0.5,
}

# ============================================================================
# LOCATION CONFIGURATION
# ============================================================================

LOCATION_TYPES = ['Urban', 'Semi-Urban', 'Rural']

LOCATION_MULTIPLIER = {
    'Urban': 1.0,
    'Semi-Urban': 0.95,
    'Rural': 0.85,
}

# ============================================================================
# DECISION ENGINE CONFIGURATION
# ============================================================================

DECISION_CONFIDENCE_LEVELS = {
    'Approved_Excellent': 0.92,
    'Approved_Good': 0.85,
    'Conditional_Approval': 0.78,
    'Review_Required': 0.65,
    'Rejected': 0.88,
}

# ============================================================================
# DATA STORAGE CONFIGURATION
# ============================================================================

DATA_DIR = "data"
LOGS_DIR = "logs"
RECORDS_FILE = "loan_applications.csv"
MODELS_DIR = "models"

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================

DATABASE_TYPE = "sqlite"
DATABASE_FILE = "loan_approval.db"

# Optional MySQL Configuration (when DATABASE_TYPE = "mysql")
# MYSQL_HOST = "localhost"
# MYSQL_PORT = 3306
# MYSQL_USER = "loan_user"
# MYSQL_PASSWORD = "loan_password"
# MYSQL_DATABASE = "loan_approval_db"

# ============================================================================
# UI CONFIGURATION
# ============================================================================

UI_PORT = 3000
UI_HOST = "localhost"
UI_THEME = "light"

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "logs/application.log"
