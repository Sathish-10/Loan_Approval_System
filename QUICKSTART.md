# Intelligent Loan Approval System - Quick Start

## ⚡ Quick Start (30 seconds)

```bash
# Navigate to project directory
cd Intelligent_Loan_Approval_System

# Start the system
bash scripts/start_system.sh
```

Then open your browser:
- **Web UI**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/docs

## 📁 Project Structure

```
backend/
  ├── core/                  # Decision engine & financial calculations
  │   ├── decision_engine.py # Loan approval logic
  │   └── financial_calculator.py
  ├── services/              # Business logic
  │   └── loan_processor.py
  ├── main.py               # FastAPI application
  └── schemas.py            # Data models

ui/
  └── pages/                # HTML UI pages
      └── loan_application_form.html

config/
  └── application_config.py # Configuration settings

tests/                       # Test suites
scripts/                     # Utility scripts
docs/                        # Documentation
```

## 🚀 API Endpoints

- `POST /api/applications` - Submit new loan application
- `GET /api/applications/{applicant_id}` - Get application status
- `GET /api/applications` - List all applications
- `GET /api/stats` - Get statistics
- `GET /api/health` - Health check

## 📊 Sample Request

```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 50000,
    "employment_type": "Salaried",
    "credit_score": 750,
    "existing_liabilities": 100000,
    "location": "Urban",
    "loan_amount": 300000,
    "tenure_months": 60,
    "interest_rate": 8.5
  }'
```

## ✨ Features

- **Fast Decisions**: < 5 second response time using rule-based engine
- **Smart Risk Assessment**: Multi-factor risk scoring
- **Real-time Metrics**: DTI, LTI, EMI calculations
- **RESTful API**: Easy integration with external systems
- **Web UI**: User-friendly application form

## 🔧 Requirements

- Python 3.8+
- pip/venv

## 📖 For More Details

See the [docs/](docs/) directory for detailed documentation.
