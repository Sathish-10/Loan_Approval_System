# 🔐 Environment Setup Guide

## ✅ Status: `.env` File Created

The `.env` file has been created in your project root directory.

**Location**: `/home/ubuntu/Desktop/Intelligent_Loan_Approval_System/.env`

---

## 📝 Current .env Contents

```
ANTHROPIC_API_KEY=sk-ant-your-api-key-here
```

## 🔄 How to Update with Your Actual API Key

### **Step 1: Get Your API Key**

1. Go to [https://console.anthropic.com](https://console.anthropic.com)
2. Sign in to your account
3. Click **"API Keys"** in the left sidebar
4. Click **"Create Key"** button
5. Copy your API key (starts with `sk-ant-`)
6. **Keep it safe** - you won't see it again!

Example API key format:
```
sk-ant-abcdefghijklmnopqrstuvwxyz1234567890
```

### **Step 2: Edit .env File**

**Option 1: Using Text Editor**

Open `.env` file in your favorite editor:
```bash
# Linux/Mac
nano .env
# or
vim .env
# or use VS Code
code .env

# Windows
notepad .env
```

Replace the placeholder:
```
# BEFORE:
ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# AFTER:
ANTHROPIC_API_KEY=sk-ant-abcdefghijklmnopqrstuvwxyz1234567890
```

Save the file.

**Option 2: Using Command Line**

**Linux/Mac:**
```bash
sed -i 's/sk-ant-your-api-key-here/sk-ant-YOUR-ACTUAL-KEY-HERE/g' .env
```

**Windows PowerShell:**
```powershell
(Get-Content .env) -replace 'sk-ant-your-api-key-here', 'sk-ant-YOUR-ACTUAL-KEY-HERE' | Set-Content .env
```

**Windows Command Prompt:**
```cmd
@echo ANTHROPIC_API_KEY=sk-ant-YOUR-ACTUAL-KEY-HERE > .env
```

### **Step 3: Verify the Setup**

Check that your .env file has the correct key:

```bash
cat .env
```

You should see:
```
ANTHROPIC_API_KEY=sk-ant-abcdefghijklmnopqrstuvwxyz1234567890
```

### **Step 4: Load the Environment Variables**

**Python will automatically load from .env using:**

```python
from dotenv import load_dotenv
import os

load_dotenv()  # Loads .env file
api_key = os.getenv("ANTHROPIC_API_KEY")
```

Or it will be loaded when you run:

```bash
# Linux/Mac
source .env

# Windows PowerShell
. .\.env
```

---

## ✨ Complete Setup Checklist

- [ ] Created `.env` file (✅ Done)
- [ ] Got API key from console.anthropic.com
- [ ] Updated `.env` with actual API key
- [ ] Verified `.env` has correct key
- [ ] `.env` is in `.gitignore` (✅ Already added)
- [ ] Ready to use agents

---

## 🧪 Test Your Setup

### **Python Test Script**

```python
# test_env.py
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Check if API key is set
api_key = os.getenv("ANTHROPIC_API_KEY")

if api_key:
    if api_key == "sk-ant-your-api-key-here":
        print("❌ ERROR: API key is still the placeholder!")
        print("Please replace it with your actual API key from console.anthropic.com")
    else:
        print("✅ API Key is set correctly!")
        print(f"   First 20 chars: {api_key[:20]}...")
        
        # Try to initialize LLM
        try:
            from backend.llm_config import get_llm
            llm = get_llm()
            print("✅ LLM initialized successfully!")
        except Exception as e:
            print(f"❌ LLM initialization failed: {e}")
else:
    print("❌ ERROR: ANTHROPIC_API_KEY not set!")
    print("Make sure .env file exists and has the correct content")
```

Run the test:
```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System
python test_env.py
```

---

## 🚀 Quick Start After Setup

Once your `.env` is configured:

```python
from dotenv import load_dotenv
from backend.agents import LoanDecisionAgentV2

# Load environment
load_dotenv()

# Create agent
agent = LoanDecisionAgentV2()

# Make a decision
result = agent.make_lending_decision({
    "applicant_id": "APP001",
    "age": 35,
    "monthly_income": 50000,
    "employment_type": "Salaried",
    "credit_score": 720,
    "location": "Urban",
    "loan_amount": 300000,
    "tenure_months": 60,
    "interest_rate": 8.5,
})

print(f"Decision: {result['decision']}")
print(f"Confidence: {result['confidence_level']:.2%}")
```

---

## 📂 File Structure

```
Intelligent_Loan_Approval_System/
├── .env                    ← 🔐 Your actual API key (DO NOT COMMIT)
├── .env.example            ← 📋 Template for reference
├── .gitignore              ← Already includes .env
├── backend/
│   ├── llm_config.py       ← Reads from .env
│   ├── agents/
│   │   ├── state.py
│   │   ├── prompts.py
│   │   ├── applicant_profile_agent_v2.py
│   │   ├── financial_risk_agent_v2.py
│   │   ├── loan_decision_agent_v2.py
│   │   └── compliance_orchestrator_v2.py
│   └── api_v2.py
└── requirements.txt
```

---

## 🔒 Security Reminders

### **DO:**
- ✅ Keep `.env` file private
- ✅ Add `.env` to `.gitignore` (already done)
- ✅ Use environment variables for secrets
- ✅ Rotate API keys periodically
- ✅ Use different keys for dev/staging/prod

### **DON'T:**
- ❌ Commit `.env` to Git
- ❌ Share your API key
- ❌ Hardcode API key in code
- ❌ Push `.env` to GitHub/public repos
- ❌ Include API key in screenshots

---

## 🆘 Troubleshooting

### **Problem: "ANTHROPIC_API_KEY environment variable not set"**

**Solution:**
1. Check `.env` file exists: `cat .env`
2. Verify it has your real API key (not the placeholder)
3. Make sure to call `load_dotenv()` in your Python code
4. Restart your terminal/IDE

### **Problem: "Invalid API key"**

**Solution:**
1. Double-check your API key from console.anthropic.com
2. Make sure there are no extra spaces or quotes
3. Verify the key starts with `sk-ant-`
4. Try creating a new API key if the old one is expired

### **Problem: .env file not found**

**Solution:**
```bash
# Check if file exists
ls -la .env

# If not, create it
touch .env
# Then add content
echo 'ANTHROPIC_API_KEY=sk-ant-your-key' >> .env
```

---

## 📚 Additional Configuration

You can add more variables to `.env`:

```bash
# API Settings
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Server Settings
PORT=8000
HOST=0.0.0.0

# Logging
LOG_LEVEL=INFO

# Optional: Database
DATABASE_URL=postgresql://user:pass@localhost/db
```

Then load them in Python:

```python
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
port = int(os.getenv("PORT", 8000))
log_level = os.getenv("LOG_LEVEL", "INFO")
```

---

## ✅ You're All Set!

Once you update the `.env` file with your actual API key, you can:

1. Run the LLM agents
2. Start the FastAPI server
3. Process loan applications with AI
4. Get intelligent decisions from Claude Sonnet

**Next Step**: Replace the placeholder in `.env` with your real API key and test!

---

**Questions?** See `QUICKSTART_LLM_AGENTS.md` or `backend/agents/README_V2.md`
