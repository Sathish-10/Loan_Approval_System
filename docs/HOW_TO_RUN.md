# 🚀 How to Run the Intelligent Loan Approval System

Complete step-by-step guide to run the four-agent intelligent loan approval system.

---

## 📋 System Requirements

- **Python:** 3.11+
- **Virtual Environment:** venv (already created)
- **Ports:** 8000-8004 must be available
- **Memory:** 2GB+
- **Disk Space:** 500MB+

---

## ⚡ Quick Start (3 Steps)

### Step 1: Activate Virtual Environment

```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
source venv/bin/activate
```

### Step 2: Start All Servers (in separate terminals)

**Terminal 1 - Main FastAPI Backend (Port 8000):**
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
source venv/bin/activate
python -m uvicorn backend.api:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Applicant Profile Agent (Port 8001):**
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System/backend
source venv/bin/activate
python mcp_server.py
```

**Terminal 3 - Financial Risk Agent (Port 8002):**
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System/backend
source venv/bin/activate
python risk_analysis_mcp_server.py
```

**Terminal 4 - Decision Agent (Port 8003):**
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System/backend
source venv/bin/activate
python decision_mcp_server.py
```

**Terminal 5 - Compliance & Action Orchestrator (Port 8004):**
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System/backend
source venv/bin/activate
python notification_system_mcp_server.py
```

### Step 3: Verify All Services Running

```bash
# In another terminal, run:
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
curl http://localhost:8003/health
curl http://localhost:8004/health
```

Expected output: `{"status":"ok",...}` for each service.

---

## 🌐 Access the System

### Web Application (Streamlit UI)

```bash
# In another terminal:
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
source venv/bin/activate
streamlit run app.py
```

Then open: **http://localhost:8501**

### API Documentation

- **Main Backend:** http://localhost:8000/docs
- **Profile Agent:** http://localhost:8001/docs
- **Risk Agent:** http://localhost:8002/docs
- **Decision Agent:** http://localhost:8003/docs
- **Orchestrator:** http://localhost:8004/docs

---

## 🧪 Test the System

### Option 1: Using Streamlit UI

1. Open http://localhost:8501
2. Navigate to "Loan Application" page
3. Fill in applicant details:
   - Applicant ID: APP001
   - Age: 35
   - Monthly Income: ₹75,000
   - Employment: Salaried
   - Credit Score: 720
   - Location: Urban
   - Loan Amount: ₹500,000
   - Tenure: 60 months
   - Interest Rate: 8.5%
4. Click "Submit Application"
5. View results on "View Records" page

### Option 2: Using cURL Commands

**Test Complete Workflow:**
```bash
curl -X POST http://localhost:8004/mcp/tools/orchestrate-decision \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 75000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "location": "Urban",
    "loan_amount": 500000,
    "tenure_months": 60,
    "interest_rate": 8.5,
    "existing_liabilities": 0
  }'
```

**Test Profile Analysis:**
```bash
curl -X POST http://localhost:8001/mcp/tools/profile-summary \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 75000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "existing_liabilities": 0,
    "location": "Urban",
    "loan_amount": 500000,
    "tenure_months": 60,
    "interest_rate": 8.5
  }'
```

**Test Financial Risk Analysis:**
```bash
curl -X POST http://localhost:8002/mcp/tools/financial-risk-summary \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 75000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "existing_liabilities": 0,
    "location": "Urban",
    "loan_amount": 500000,
    "tenure_months": 60,
    "interest_rate": 8.5
  }'
```

**Test Decision Synthesis:**
```bash
curl -X POST http://localhost:8003/mcp/tools/make-decision \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 75000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "location": "Urban",
    "loan_amount": 500000,
    "tenure_months": 60,
    "interest_rate": 8.5,
    "existing_liabilities": 0
  }'
```

### Option 3: Using Python Test Script

```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
source venv/bin/activate
python << 'EOF'
from backend.agents.compliance_orchestrator import ComplianceOrchestrator

orchestrator = ComplianceOrchestrator()

applicant = {
    "applicant_id": "TEST-001",
    "age": 35,
    "monthly_income": 75000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "existing_liabilities": 0,
    "location": "Urban",
    "loan_amount": 500000,
    "tenure_months": 60,
    "interest_rate": 8.5
}

result = orchestrator.orchestrate_loan_decision(applicant)
print(f"Action: {result['action_taken']}")
print(f"Case ID: {result['case_id']}")
print(f"Risk Score: {result['decision_details']['risk_score']}/100")
print(f"Confidence: {result['decision_details']['confidence_percentage']:.1f}%")
EOF
```

---

## 📊 View Analytics

Navigate to "Analytics" page in Streamlit UI to see:
- Total applications processed
- Approval rate
- Average credit score
- Average income
- Average loan amount
- Approval breakdown by status

---

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process (replace PID with actual process ID)
kill -9 <PID>

# Alternative: Use different port
python -m uvicorn backend.api:app --port 8050
```

### Virtual Environment Issues

```bash
# Recreate virtual environment
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Missing Dependencies

```bash
source venv/bin/activate
pip install -r requirements.txt

# Or install individually:
pip install fastapi uvicorn pydantic streamlit
```

### Import Errors

```bash
# Ensure you're in the correct directory
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System

# Add to Python path if needed
export PYTHONPATH="${PYTHONPATH}:/home/ubuntu/Desktop/Intelligent_Loan_Approval_System"
```

---

## 📁 Project Structure

```
Intelligent_Loan_Approval_System/
├── app.py                          # Streamlit UI
├── config.py                       # Configuration (weights, thresholds)
├── utils.py                        # Financial utilities
├── models.py                       # ML models
├── requirements.txt                # Dependencies
├── venv/                          # Virtual environment
├── backend/
│   ├── api.py                     # Main FastAPI (Port 8000)
│   ├── mcp_server.py              # Profile Agent (Port 8001)
│   ├── risk_analysis_mcp_server.py # Risk Agent (Port 8002)
│   ├── decision_mcp_server.py     # Decision Agent (Port 8003)
│   ├── notification_system_mcp_server.py # Orchestrator (Port 8004)
│   ├── schemas.py                 # Pydantic models
│   ├── database.py                # Database layer
│   └── agents/
│       ├── applicant_profile_agent.py
│       ├── financial_risk_agent.py
│       ├── loan_decision_agent.py
│       └── compliance_orchestrator.py
└── [Documentation files]
```

---

## 🎯 Complete Workflow Example

1. **User submits loan application** via Streamlit UI
   ↓
2. **Main Backend (Port 8000)** receives request
   ↓
3. **Profile Agent (Port 8001)** analyzes applicant background
   - Income Stability Score
   - Employment Risk
   - Credit History
   ↓
4. **Risk Agent (Port 8002)** assesses financial risk
   - DTI Analysis
   - Credit Score Risk
   - Loan Amount Risk
   - Anomalies
   ↓
5. **Decision Agent (Port 8003)** synthesizes decision
   - Combined Risk Score
   - Classification (Approve/Conditional/Review/Reject)
   - Confidence Level
   ↓
6. **Orchestrator (Port 8004)** executes workflow
   - Takes action
   - Sends notifications
   - Logs compliance
   - Assigns Case ID
   ↓
7. **Result displayed** to user in Streamlit UI

---

## 📊 API Endpoints Reference

### Profile Agent (Port 8001)
- `POST /mcp/tools/analyze-income-stability` - Income analysis
- `POST /mcp/tools/evaluate-employment-risk` - Employment assessment
- `POST /mcp/tools/summarize-credit-history` - Credit analysis
- `POST /mcp/tools/check-completeness` - Data completeness
- `POST /mcp/tools/profile-summary` - Complete profile analysis

### Risk Agent (Port 8002)
- `POST /mcp/tools/analyze-dti` - DTI analysis
- `POST /mcp/tools/assess-credit-risk` - Credit risk assessment
- `POST /mcp/tools/evaluate-loan-risk` - Loan risk evaluation
- `POST /mcp/tools/detect-anomalies` - Anomaly detection
- `POST /mcp/tools/financial-risk-summary` - Complete risk analysis

### Decision Agent (Port 8003)
- `POST /mcp/tools/make-decision` - Lending decision
- `POST /mcp/tools/decision-rationale` - Decision explanation
- `POST /mcp/tools/compare-applicants` - Portfolio analysis

### Orchestrator (Port 8004)
- `POST /mcp/tools/orchestrate-decision` - Complete workflow
- `POST /mcp/tools/get-case-status` - Case tracking
- `POST /mcp/tools/list-cases` - Case listing
- `POST /mcp/tools/get-compliance-report` - Compliance reporting

---

## ✅ Verification Checklist

After starting all services, verify:

- [ ] Main Backend running on Port 8000
- [ ] Profile Agent running on Port 8001
- [ ] Risk Agent running on Port 8002
- [ ] Decision Agent running on Port 8003
- [ ] Orchestrator running on Port 8004
- [ ] Streamlit UI accessible at Port 8501
- [ ] All health check endpoints return OK
- [ ] Can submit new application via UI
- [ ] Application data appears in View Records
- [ ] Analytics page shows statistics

---

## 🔍 Monitoring

### Check Service Status

```bash
# Test all health endpoints
for port in 8000 8001 8002 8003 8004; do
  echo "Checking Port $port..."
  curl -s http://localhost:$port/health | jq '.'
done
```

### View Live Logs

```bash
# Each service outputs logs to terminal
# Watch the terminal where you started each service
```

### Monitor Database

```bash
# Check application records
curl http://localhost:8000/api/applications
```

---

## 🚀 Performance Tips

1. **Run on SSD** for faster file access
2. **Allocate 2GB+ RAM** for smooth operation
3. **Use modern browser** (Chrome, Firefox, Safari) for Streamlit
4. **Close unused terminals** to reduce resource usage
5. **Cache API responses** for repeated queries

---

## 📞 Need Help?

Check documentation:
- `START_HERE.md` - Project overview
- `QUICKSTART.md` - Quick reference
- `README.md` - Full documentation
- `PROJECT_STRUCTURE.md` - Architecture details
- `BACKEND_SUMMARY.md` - Backend reference

---

**Status:** ✅ **PRODUCTION READY**  
**Version:** 1.0.0  
**Last Updated:** July 2, 2026
