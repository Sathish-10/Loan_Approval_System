# 🏦 Running the Intelligent Loan Approval System

## ⚡ Quick Start (30 seconds)

### Option 1: Automated Start Script (Recommended)

```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
./START.sh
```

Then open your browser to: **http://localhost:8080/ui.html**

### Option 2: Manual Start

```bash
# In Terminal 1: Start Backend API
source venv/bin/activate
python3 backend/api_v2.py

# In Terminal 2: Start Web Server
source venv/bin/activate
python3 web_server.py
```

Then open your browser to: **http://localhost:8080/ui.html**

---

## 📊 System Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     Web Browser                                │
│                  (http://localhost:8080)                       │
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │            HTML5 / JavaScript UI (ui.html)              │ │
│  │  • Loan Application Form                                │ │
│  │  • Real-time Decision Display                           │ │
│  │  • Risk Metrics Visualization                           │ │
│  └──────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────┘
          │
          │ REST API (http://localhost:8080/ui.html)
          │
┌─────────▼────────────────────────────────────────────────────────┐
│                  Web Server (port 8080)                          │
│              Serves ui.html + Handles CORS                       │
└─────────┬────────────────────────────────────────────────────────┘
          │
          │ REST API Calls (http://localhost:8000/api/applications)
          │
┌─────────▼────────────────────────────────────────────────────────┐
│             FastAPI Backend (port 8000)                          │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │         Intelligent Loan Approval API v2                 │ │
│  │  POST /api/applications - Submit loan application        │ │
│  │  GET  /api/docs - Interactive API documentation         │ │
│  └────────────────────────────────────────────────────────────┘ │
│                          │                                       │
│  ┌──────────────────────▼───────────────────────────────────┐   │
│  │        Claude Sonnet LLM Agents (LangGraph)             │   │
│  │                                                          │   │
│  │  1. ApplicantProfileAgent                              │   │
│  │     • Income Stability Analysis                         │   │
│  │     • Employment Risk Assessment                        │   │
│  │     • Credit History Evaluation                         │   │
│  │                                                          │   │
│  │  2. FinancialRiskAgent                                 │   │
│  │     • DTI Ratio Analysis                               │   │
│  │     • Credit Risk Assessment                           │   │
│  │     • Anomaly Detection                                │   │
│  │                                                          │   │
│  │  3. LoanDecisionAgent                                  │   │
│  │     • Synthesize Profile & Financial Analyses          │   │
│  │     • Make Lending Decision                            │   │
│  │     • Generate Recommendation                          │   │
│  │                                                          │   │
│  │  4. ComplianceOrchestrator                            │   │
│  │     • Coordinate Full Workflow                         │   │
│  │     • Action Determination                             │   │
│  │     • Compliance Logging                               │   │
│  └──────────────────────────────────────────────────────────┘   │
└──────────────────┬───────────────────────────────────────────────┘
                   │
                   │ SQL Queries
                   │
        ┌──────────▼──────────┐
        │   MySQL Database    │
        │                     │
        │ loan_approval_db    │
        │ • Applications      │
        │ • Cases             │
        └─────────────────────┘
```

---

## 🌐 Access Points

| Service | URL | Purpose |
|---------|-----|---------|
| **Web UI** | http://localhost:8080/ui.html | User-friendly loan application form |
| **API Docs** | http://localhost:8000/api/docs | Interactive API documentation (Swagger) |
| **API Endpoint** | http://localhost:8000/api/applications | POST loan applications here |
| **Backend Logs** | `logs/backend.log` | FastAPI server logs |
| **Web Server Logs** | `logs/web_server.log` | Web server logs |

---

## 📝 Using the System

### Step 1: Open the Web UI

Open your browser and navigate to:
```
http://localhost:8080/ui.html
```

### Step 2: Fill in the Loan Application Form

- **Applicant ID**: Unique identifier (e.g., APP001)
- **Age**: Applicant's age (18-75)
- **Monthly Income**: Monthly salary in dollars
- **Employment Type**: Salaried, Self-Employed, Freelancer, etc.
- **Credit Score**: Between 300-900
- **Existing Liabilities**: Current debt obligations
- **Location**: Urban, Suburban, or Rural
- **Loan Amount**: Requested loan amount in dollars
- **Tenure**: Loan duration in months (6-360)
- **Interest Rate**: Annual interest rate percentage

### Step 3: Submit the Application

Click the **"Get AI Decision 🤖"** button

### Step 4: View AI Decision

The system will:
1. Send your application to the backend
2. Claude Sonnet LLM analyzes the application through 4 agents
3. Return a decision with:
   - ✅ **Approval Status**: Approved / Conditional Approval / Review Required / Rejected
   - 📊 **Metrics**: EMI, DTI Ratio, LTI Ratio, Credit Score Category
   - 💯 **Confidence Score**: How confident the AI is in its decision
   - 📋 **Analysis**: Detailed explanation of the decision

---

## ⏱️ Processing Time

- **First Request**: 30-60 seconds (Claude Sonnet is analyzing)
- **Subsequent Requests**: 20-40 seconds (LLM warming up)

The delay is normal as Claude Sonnet performs:
1. **Applicant Profile Analysis** - Analyzing income, employment, credit
2. **Financial Risk Assessment** - Evaluating DTI, credit risk, anomalies
3. **Loan Decision Synthesis** - Combining all analyses
4. **Compliance Orchestration** - Final decision and action determination

---

## 🧪 Test Data

Use this sample data to test the system:

```json
{
  "applicant_id": "TEST001",
  "age": 35,
  "monthly_income": 50000,
  "employment_type": "Salaried",
  "credit_score": 750,
  "existing_liabilities": 100000,
  "location": "Urban",
  "loan_amount": 300000,
  "tenure_months": 60,
  "interest_rate": 8.5
}
```

**Expected Result**: Likely to be **APPROVED** (high income, good credit score, reasonable DTI)

---

## 🔧 API Integration

### Direct API Call (curl)

```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "TEST002",
    "age": 32,
    "monthly_income": 60000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "existing_liabilities": 80000,
    "location": "Urban",
    "loan_amount": 250000,
    "tenure_months": 60,
    "interest_rate": 8.0
  }'
```

### API Response Example

```json
{
  "applicant_id": "TEST002",
  "age": 32,
  "monthly_income": 60000,
  "approval_decision": {
    "status": "Approved",
    "is_eligible": true,
    "confidence": 0.89,
    "recommendation": "Applicant demonstrates strong financial profile with stable income, good credit history, and manageable debt-to-income ratio. Recommend approval with standard terms.",
    "ineligibility_reasons": []
  },
  "metrics": {
    "monthly_emi": 5225.47,
    "debt_to_income_ratio": 0.34,
    "loan_to_income_ratio": 4.17,
    "credit_score_category": "Good"
  }
}
```

---

## 📊 Decision Criteria

The AI considers:

1. **Applicant Profile** (25%)
   - Income stability and consistency
   - Employment type and security
   - Credit history and score
   - Application completeness

2. **Financial Risk** (35%)
   - Debt-to-Income Ratio (DTI)
   - Credit risk score
   - Loan-to-Income Ratio (LTI)
   - Anomaly detection (unusual patterns)

3. **Loan Parameters** (30%)
   - Loan amount vs income
   - Repayment capacity
   - Loan tenure

4. **Compliance & Scoring** (10%)
   - Regulatory requirements
   - Risk assessment framework
   - Final eligibility determination

---

## 🛠️ Troubleshooting

### Backend Won't Start

```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill the process
lsof -ti:8000 | xargs kill -9

# Try starting again
python3 backend/api_v2.py
```

### Web UI Not Loading

```bash
# Check if web server is running
lsof -i :8080

# Check web server logs
tail -f logs/web_server.log

# Restart web server
python3 web_server.py
```

### MySQL Connection Error

```bash
# Check MySQL status
sudo systemctl status mysql

# Start MySQL
sudo systemctl start mysql

# Verify connection
mysql -h localhost -u loan_user -ploan_password loan_approval_db -e "SELECT 1"
```

### API Returns Error

Check the backend logs:
```bash
tail -50 logs/backend.log
```

---

## 🔍 Monitoring

### Watch Backend Logs in Real-time

```bash
tail -f logs/backend.log
```

### Watch Web Server Logs

```bash
tail -f logs/web_server.log
```

### Check Running Processes

```bash
ps aux | grep python3 | grep -E "(api_v2|web_server)"
```

---

## 🛑 Stopping the System

### If using START.sh
Simply press **Ctrl+C** in the terminal

### If started manually

In each terminal:
```bash
# Press Ctrl+C to stop the process
```

Or from another terminal:
```bash
# Kill backend
lsof -ti:8000 | xargs kill -9

# Kill web server
lsof -ti:8080 | xargs kill -9
```

---

## 📚 Architecture Components

### Frontend (ui.html)
- Pure HTML5 + CSS3 + Vanilla JavaScript
- No dependencies required
- CORS-enabled for API communication
- Responsive design for mobile/tablet

### Backend (backend/api_v2.py)
- FastAPI async web framework
- 4 LangGraph-based LLM agents
- Claude Sonnet LLM integration
- MySQL database persistence

### Database (MySQL)
- `loan_approval_db` database
- `loan_applications` table (32 columns)
- Indexed for performance
- UTF-8 charset support

### LLM Agents (LangGraph)
- ApplicantProfileAgentV2
- FinancialRiskAnalysisAgentV2
- LoanDecisionAgentV2
- ComplianceOrchestratorV2

---

## ✅ Verification Checklist

- [ ] Virtual environment activated
- [ ] Backend API running on port 8000
- [ ] Web server running on port 8080
- [ ] MySQL database connected
- [ ] Web UI accessible at http://localhost:8080/ui.html
- [ ] Can submit a loan application
- [ ] Receive AI decision within 60 seconds
- [ ] Decision displays in the UI

---

## 📞 Support

For issues, check:
1. **Backend Logs**: `logs/backend.log`
2. **Web Server Logs**: `logs/web_server.log`
3. **MySQL Status**: `sudo systemctl status mysql`
4. **Running Processes**: `ps aux | grep python3`

---

## 🎉 You're All Set!

The system is now ready to process loan applications with AI-powered decisions from Claude Sonnet LLM!

**Next Step**: Open http://localhost:8080/ui.html and submit a loan application!
