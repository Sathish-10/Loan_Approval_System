# Quick Start: Claude Sonnet LLM Agents

## 5-Minute Setup

### 1. Install Dependencies (1 min)
```bash
pip install langchain langchain-anthropic langgraph
```

### 2. Set API Key (30 seconds)
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

### 3. Test Agents (2 minutes)
```python
from backend.agents import LoanDecisionAgentV2

# Create agent
agent = LoanDecisionAgentV2()

# Test data
applicant = {
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 50000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "location": "Urban",
    "loan_amount": 300000,
    "tenure_months": 60,
    "interest_rate": 8.5,
    "existing_liabilities": 50000,
}

# Get decision
result = agent.make_lending_decision(applicant)
print(f"Decision: {result['decision']}")
print(f"Confidence: {result['confidence_level']:.2%}")
```

## Architecture in 30 Seconds

```
Applicant Data
    ↓
Profile Agent (LLM analyzes income, employment, credit)
    ↓
Risk Agent (LLM assesses financial risk)
    ↓
Decision Agent (LLM synthesizes decision)
    ↓
Orchestrator (Creates case, notifications, logs)
    ↓
Final Decision
```

## Available Agents

### 1. ApplicantProfileAgentV2
Analyzes applicant profile
```python
from backend.agents import ApplicantProfileAgentV2

agent = ApplicantProfileAgentV2()
profile = agent.generate_profile_summary(applicant_data)

# Returns: income_stability, employment_risk, credit_history, overall_risk_score
```

### 2. FinancialRiskAnalysisAgentV2
Assesses financial risk
```python
from backend.agents import FinancialRiskAnalysisAgentV2

agent = FinancialRiskAnalysisAgentV2()
risk = agent.generate_risk_analysis_summary(applicant_data)

# Returns: dti_analysis, credit_risk, loan_amount_risk, combined_score
```

### 3. LoanDecisionAgentV2
Makes final lending decision
```python
from backend.agents import LoanDecisionAgentV2

agent = LoanDecisionAgentV2()
decision = agent.make_lending_decision(applicant_data)

# Returns: Approved/Conditional/Review/Rejected + reasoning
```

### 4. ComplianceOrchestratorV2
Full workflow orchestration
```python
from backend.agents import ComplianceOrchestratorV2

orchestrator = ComplianceOrchestratorV2()
result = orchestrator.orchestrate_loan_decision(applicant_data)

# Returns: case_id, action, notifications, compliance_log
```

## Use in FastAPI

```python
from fastapi import FastAPI
from backend.agents import LoanDecisionAgentV2

app = FastAPI()
agent = LoanDecisionAgentV2()

@app.post("/loan-decision")
async def get_decision(applicant_data: dict):
    return agent.make_lending_decision(applicant_data)
```

## Common Tasks

### Check Decision Quality
```python
result = agent.make_lending_decision(applicant_data)

# Decision: Approved/Conditional Approval/Review Required/Rejected
print(f"Decision: {result['decision']}")

# Risk Score: 0-100 (lower is better)
print(f"Risk: {result['risk_score']}/100")

# Confidence: 0-1 (higher is better)
print(f"Confidence: {result['confidence_level']:.2%}")

# Explanation from LLM
print(f"Why: {result['explanation']}")
```

### Get All Details
```python
# Profile analysis
profile = ApplicantProfileAgentV2().generate_profile_summary(applicant_data)
print(f"Income Stability: {profile['income_stability']['level']}")
print(f"Employment Risk: {profile['employment_risk']['risk_level']}")

# Financial risk
risk = FinancialRiskAnalysisAgentV2().generate_risk_analysis_summary(applicant_data)
print(f"DTI: {risk['dti_analysis']['dti_percentage']:.1f}%")
print(f"Anomalies: {risk['anomaly_detection']['anomaly_count']}")

# Decision
decision = LoanDecisionAgentV2().make_lending_decision(applicant_data)
print(f"Factors: {decision['key_decision_factors']}")
print(f"Conditions: {decision['approval_conditions']}")
```

### Orchestrate Full Process
```python
orchestrator = ComplianceOrchestratorV2()
result = orchestrator.orchestrate_loan_decision(applicant_data)

# Get case ID
case_id = result['case_id']

# Get action taken
action = result['action_taken']

# Get notifications sent
notifications = result['notifications_sent']

# Get case status later
status = orchestrator.get_case_status(case_id)
```

## Input Format

Required fields:
```python
applicant_data = {
    "applicant_id": "APP001",              # String
    "age": 35,                             # 18-75
    "monthly_income": 50000,               # ₹
    "employment_type": "Salaried",         # Salaried, Self-Employed, Business Owner, Freelancer, Retired
    "credit_score": 720,                   # 300-900
    "location": "Urban",                   # Urban, Semi-Urban, Rural
    "loan_amount": 300000,                 # ₹
    "tenure_months": 60,                   # 6-360
    "interest_rate": 8.5,                  # %
    "existing_liabilities": 50000,         # ₹ (optional, default 0)
}
```

## Output Format

Decision output:
```python
{
    "applicant_id": "APP001",
    "decision": "Approved",                        # or Conditional Approval, Review Required, Rejected
    "risk_score": 28.5,                            # 0-100
    "risk_level": "Low",                           # Minimal, Low, Medium, High, Critical
    "confidence_level": 0.87,                      # 0-1
    "is_eligible": True,                           # True/False
    "key_decision_factors": [...],                 # List of factors
    "explanation": "Detailed LLM reasoning...",    # From Claude
    "approval_conditions": [],                     # If conditional
    "recommended_loan_amount": {...},
    "recommended_interest_rate": {...}
}
```

## Troubleshooting

### Error: API Key Not Set
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Error: Module Not Found
```bash
pip install langchain langchain-anthropic langgraph
```

### Error: Timeout
- Use async endpoints
- Check API quotas
- Implement retry logic

### Error: Invalid JSON from LLM
- Check prompt formatting
- Adjust temperature
- Check Claude response format

## Next Steps

1. **Test Locally**
   - Run the quick test above
   - Verify decisions make sense

2. **Read Full Documentation**
   - See `backend/agents/README_V2.md`
   - See `IMPLEMENTATION_GUIDE_V2.md`

3. **Deploy**
   - Test with real data
   - Monitor accuracy
   - Gather feedback

4. **Customize**
   - Adjust prompts in `prompts.py`
   - Modify temperatures in `llm_config.py`
   - Add new analyses as needed

## Key Files

- **Agents**: `backend/agents/*_v2.py`
- **LLM Config**: `backend/llm_config.py`
- **State Models**: `backend/agents/state.py`
- **Prompts**: `backend/agents/prompts.py`
- **New API**: `backend/api_v2.py`
- **Documentation**: `backend/agents/README_V2.md`

## Features

✅ **AI-Powered Analysis** - Uses Claude Sonnet for intelligent reasoning  
✅ **Accurate Calculations** - Python utilities for deterministic math  
✅ **Type-Safe** - Pydantic models ensure data integrity  
✅ **Async Ready** - Full async support for concurrent requests  
✅ **Explainable** - Detailed reasoning for every decision  
✅ **Extensible** - Easy to add new analyses and customizations  
✅ **Compliant** - Built-in compliance logging and audit trail  

---

**Ready to go!** Start with the test above and explore the documentation.
