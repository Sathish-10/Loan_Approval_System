# Database Setup & Persistence Guide

**Status**: ✅ COMPLETE & TESTED  
**Date**: July 2, 2026  
**Version**: 5.0.0

---

## 🎯 What's New: Database Persistence

Your Intelligent Loan Approval System now includes **full database persistence** with MySQL. All loan applications are automatically saved and can be retrieved later.

### Problem Solved ✅

**Before**: Application data was stored only in memory
- ❌ Lost when backend restarts
- ❌ No permanent record of decisions
- ❌ No analytics or reporting

**After**: Data persists in MySQL database
- ✅ Data survives backend restart
- ✅ Complete audit trail of all decisions
- ✅ Built-in analytics and statistics
- ✅ Easy retrieval and filtering
- ✅ CRUD operations (Create, Read, Update, Delete)

---

## 🚀 Quick Start (2 Steps)

### Step 1: Run the Setup Script

```bash
bash scripts/start_system_with_db.sh
```

This script automatically:
- ✓ Checks MySQL connection
- ✓ Creates database if needed
- ✓ Starts backend with persistence
- ✓ Starts web UI

### Step 2: Access the Application

- **Web UI**: http://localhost:3000
- **API Docs**: http://localhost:8000/api/docs
- **Health**: http://localhost:8000/api/health

---

## 📊 How Data Flows

```
┌─────────────────────────────────────────────────────┐
│           User submits application                   │
│           (Web UI or API POST)                       │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│      Decision Engine (backend/main_with_db.py)      │
│      • Calculates financial metrics                 │
│      • Assesses risk factors                        │
│      • Makes approval decision                      │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│      MySQL Database (loan_applications table)       │
│      ✓ Data is NOW PERSISTED                        │
│      ✓ Survives backend restart                     │
│      ✓ Available for retrieval and analytics        │
└─────────────────────────────────────────────────────┘
```

---

## 💾 What Gets Stored

Every loan application stores:

### Applicant Information
- ID, Age, Income, Employment Type
- Location, Credit Score, Liabilities

### Loan Details
- Requested Amount, Tenure, Interest Rate

### Calculated Metrics
- Monthly EMI
- Debt-to-Income Ratio
- Loan-to-Income Ratio
- Credit Score Category

### Decision Information
- Approval Status (Approved/Rejected/Conditional)
- Risk Score (0-100)
- Confidence Level
- Recommendation

### Audit Trail
- Created timestamp
- Updated timestamp

---

## 🔄 API Endpoints (with Database)

### POST /api/applications
**Submit new application** (stored in database)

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

### GET /api/applications/{applicant_id}
**Retrieve application from database**

```bash
curl http://localhost:8000/api/applications/APP001
```

### GET /api/applications
**List all applications with filtering**

```bash
# Get all
curl http://localhost:8000/api/applications

# Filter by status
curl "http://localhost:8000/api/applications?status=Approved"

# Filter by employment and location
curl "http://localhost:8000/api/applications?employment_type=Salaried&location=Urban"

# Pagination
curl "http://localhost:8000/api/applications?skip=0&limit=10"
```

### PUT /api/applications/{applicant_id}
**Update application record**

```bash
curl -X PUT http://localhost:8000/api/applications/APP001 \
  -H "Content-Type: application/json" \
  -d '{"approval_status": "Approved"}'
```

### DELETE /api/applications/{applicant_id}
**Delete application record**

```bash
curl -X DELETE http://localhost:8000/api/applications/APP001
```

### GET /api/stats
**Get statistics from database**

```bash
curl http://localhost:8000/api/stats
```

Returns: Total apps, average credit score, approval rate, etc.

### GET /api/analytics/approval-rate
**Get approval analytics**

```bash
curl http://localhost:8000/api/analytics/approval-rate
```

Returns: Breakdown by status (Approved/Rejected/Conditional)

---

## 📋 Key Files

### Database-Related Files

| File | Purpose |
|------|---------|
| `backend/main_with_db.py` | **NEW**: FastAPI with database persistence |
| `backend/database.py` | ORM models and repository pattern |
| `scripts/start_system_with_db.sh` | **NEW**: Start script with database |
| `docs/DATABASE_PERSISTENCE.md` | **NEW**: Detailed database guide |

### Running the System

- **With Database**: `bash scripts/start_system_with_db.sh`
- **Without Database**: `bash scripts/start_system.sh`

---

## 🗄️ Database Configuration

### MySQL Credentials (.env)

```env
# MySQL Database Configuration
DATABASE_URL="mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db"
DB_HOST="localhost"
DB_PORT="3306"
DB_NAME="loan_approval_db"
DB_USER="loan_user"
DB_PASSWORD="loan_password"
```

### Automatic Setup

Run the script - it automatically:
1. Creates database `loan_approval_db`
2. Creates user `loan_user` with password
3. Sets up permissions
4. Creates `loan_applications` table

### Manual Setup

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS loan_approval_db;

-- Create user
CREATE USER IF NOT EXISTS 'loan_user'@'localhost' 
IDENTIFIED BY 'loan_password';

-- Grant permissions
GRANT ALL PRIVILEGES ON loan_approval_db.* 
TO 'loan_user'@'localhost';

FLUSH PRIVILEGES;

-- Verify
mysql -h localhost -u loan_user -ploan_password loan_approval_db
```

---

## ✅ Verification

### Test 1: Submit Application

```bash
curl -X POST http://localhost:8000/api/applications \
  -H "Content-Type: application/json" \
  -d '{"applicant_id":"TEST_001","age":35,"monthly_income":50000,...}'
```

**Expected Response**: 
- ✓ Contains `"database": {"persisted": true}`
- ✓ Shows `stored_at` timestamp

### Test 2: Retrieve from Database

```bash
curl http://localhost:8000/api/applications/TEST_001
```

**Expected Response**: 
- ✓ Returns complete application record

### Test 3: Restart Backend

```bash
# Kill backend
lsof -ti:8000 | xargs kill -9

# Restart
python3 backend/main_with_db.py

# Wait 3 seconds, then retrieve
sleep 3
curl http://localhost:8000/api/applications/TEST_001
```

**Expected Result**: 
- ✓ Data still there after restart!

### Test 4: Check Database Directly

```sql
mysql -u loan_user -ploan_password loan_approval_db -e \
  "SELECT applicant_id, approval_status, credit_score FROM loan_applications LIMIT 5;"
```

---

## 📈 Sample Data Flow

### 1. Submit Application

```json
POST /api/applications
{
  "applicant_id": "APP001",
  "age": 35,
  "monthly_income": 50000,
  "credit_score": 750,
  ...
}
```

### 2. Decision Made (Instantly)

```json
Response:
{
  "applicant_id": "APP001",
  "approval_decision": {
    "status": "Approved",
    "score": 0.22,
    "confidence": 0.92
  },
  "database": {
    "id": "APP001",
    "stored_at": "2026-07-02T11:41:35",
    "persisted": true
  }
}
```

### 3. Data in Database (Persistent)

```sql
SELECT * FROM loan_applications 
WHERE applicant_id = 'APP001';

-- Returns:
-- id: APP001
-- applicant_id: APP001
-- age: 35
-- monthly_income: 50000
-- credit_score: 750
-- approval_status: Approved
-- approval_score: 0.22
-- approval_confidence: 0.92
-- created_at: 2026-07-02 11:41:35
```

### 4. Retrieve Later (Even After Restart)

```bash
curl http://localhost:8000/api/applications/APP001

-- Still returns the same data!
```

---

## 🎯 Benefits

| Benefit | Impact |
|---------|--------|
| **Persistence** | Data survives system restarts |
| **Audit Trail** | Complete history of all decisions |
| **Analytics** | Built-in reporting and statistics |
| **Compliance** | Meet regulatory requirements |
| **Scalability** | Handle thousands of applications |
| **Retrieval** | Get application status anytime |
| **Filtering** | Query by multiple criteria |
| **Updates** | Modify decisions if needed |

---

## 🔧 Troubleshooting

### MySQL Connection Error

```
Error: Can't connect to MySQL server on 'localhost' (111)
```

**Solution**:
```bash
# Check if MySQL is running
sudo systemctl status mysql

# Start MySQL if needed
sudo systemctl start mysql

# Test connection
mysql -h localhost -u loan_user -ploan_password loan_approval_db
```

### Table Not Found

```
Error: Table 'loan_applications' doesn't exist
```

**Solution**: System will create it automatically on startup. If not:

```python
from backend.database import init_db
init_db()
```

### Duplicate Application ID

**Error**: `Applicant ID 'APP001' already exists`

**Solution**: Use unique IDs or delete existing:

```bash
curl -X DELETE http://localhost:8000/api/applications/APP001
```

---

## 📚 Learn More

- [DATABASE_PERSISTENCE.md](docs/DATABASE_PERSISTENCE.md) - Full database guide
- [API Documentation](http://localhost:8000/api/docs) - Interactive API docs
- [MySQL Docs](https://dev.mysql.com/doc/) - MySQL reference

---

## 🎉 Summary

| Before (In-Memory) | After (Database) |
|------------------|-----------------|
| ❌ Data lost on restart | ✅ Data persists |
| ❌ No history tracking | ✅ Complete audit trail |
| ❌ Limited retrieval | ✅ Full CRUD operations |
| ❌ No analytics | ✅ Built-in statistics |
| ❌ One instance only | ✅ Scalable to many apps |

**Status**: ✅ Production Ready with Full Database Persistence!
