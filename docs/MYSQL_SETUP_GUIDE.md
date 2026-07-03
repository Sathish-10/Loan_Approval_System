# MySQL Setup Guide

## Overview

Your Intelligent Loan Approval System has been migrated from PostgreSQL to **MySQL**. This guide will walk you through setting up MySQL and initializing the database.

---

## 📋 What Was Changed

### 1. **Configuration Files Updated**
- `.env` - Added MySQL connection credentials
- `backend/requirements.txt` - Added MySQL Python packages
- `backend/database.py` - Updated to use MySQL connection string

### 2. **MySQL Credentials in .env**

```env
# MySQL Database Configuration
DATABASE_URL="mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db"
DB_HOST="localhost"
DB_PORT="3306"
DB_NAME="loan_approval_db"
DB_USER="loan_user"
DB_PASSWORD="loan_password"
```

---

## 🚀 Setup Steps

### Step 1: Install MySQL Server

**On Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install mysql-server -y
```

**On macOS (with Homebrew):**
```bash
brew install mysql
```

**On Windows:**
- Download from [MySQL Official Website](https://dev.mysql.com/downloads/mysql/)
- Run the installer and follow the setup wizard

### Step 2: Start MySQL Service

**On Ubuntu/Debian:**
```bash
sudo systemctl start mysql
sudo systemctl enable mysql  # Enable on boot
```

**On macOS:**
```bash
brew services start mysql
```

**On Windows:**
- MySQL should start automatically after installation

### Step 3: Verify MySQL is Running

```bash
mysql --version
# Output: mysql  Ver 8.0.x for Linux on x86_64, etc.
```

### Step 4: Run the Setup Script

```bash
cd /home/ubuntu/Desktop/Intelligent_Loan_Approval_System

# Run the setup script
python setup_mysql.py
```

**Expected Output:**
```
======================================================================
MySQL Database Setup for Intelligent Loan Approval System
======================================================================

📌 Configuration:
   Host: localhost
   Port: 3306
   Database: loan_approval_db
   User: loan_user

1️⃣ Connecting to MySQL as root...
✅ Connected to MySQL successfully

2️⃣ Creating database 'loan_approval_db'...
✅ Database 'loan_approval_db' created/verified

3️⃣ Creating user 'loan_user'...
✅ User 'loan_user' created

4️⃣ Granting privileges to 'loan_user'...
✅ All privileges granted to 'loan_user'

5️⃣ Connecting as application user...
✅ Connected as application user

6️⃣ Creating table 'loan_applications'...
✅ Table 'loan_applications' created/verified

7️⃣ Testing database connection...
✅ Connected to database: loan_approval_db
✅ Tables in database: 1
   • loan_applications

======================================================================
✅ MySQL SETUP COMPLETE!
======================================================================
```

---

## 🔧 Configuration

### Current MySQL Settings

| Setting | Value |
|---------|-------|
| **Host** | localhost |
| **Port** | 3306 |
| **Database** | loan_approval_db |
| **User** | loan_user |
| **Password** | loan_password |
| **Character Set** | utf8mb4 |

### Change MySQL Credentials (Optional)

If you want to use different credentials:

1. **Update .env file:**
   ```env
   DATABASE_URL="mysql+pymysql://your_user:your_password@your_host:3306/your_db"
   DB_USER="your_user"
   DB_PASSWORD="your_password"
   DB_HOST="your_host"
   DB_PORT="your_port"
   DB_NAME="your_db"
   ```

2. **Update setup_mysql.py:**
   ```python
   MYSQL_ROOT_PASSWORD = "your_root_password"
   ```

3. **Re-run setup:**
   ```bash
   python setup_mysql.py
   ```

---

## 📊 Database Schema

### Table: `loan_applications`

**32 Columns:**

| Column | Type | Description |
|--------|------|-------------|
| `id` | VARCHAR(50) | Primary Key |
| `applicant_id` | VARCHAR(50) | Unique applicant identifier |
| `age` | INT | Applicant age |
| `monthly_income` | FLOAT | Monthly income |
| `employment_type` | VARCHAR(50) | Type of employment |
| `credit_score` | INT | Credit score (300-900) |
| `existing_liabilities` | FLOAT | Existing debt |
| `location` | VARCHAR(50) | Geographic location |
| `loan_amount` | FLOAT | Requested loan amount |
| `tenure_months` | INT | Loan tenure in months |
| `interest_rate` | FLOAT | Interest rate % |
| `application_date` | VARCHAR(10) | Application date |
| `application_time` | VARCHAR(8) | Application time |
| `monthly_emi` | FLOAT | Calculated EMI |
| `debt_to_income_ratio` | FLOAT | DTI ratio |
| `loan_to_income_ratio` | FLOAT | LTI ratio |
| `credit_score_category` | VARCHAR(20) | Credit category |
| `approval_status` | VARCHAR(30) | Approval status |
| `approval_score` | FLOAT | Approval score |
| `approval_recommendation` | VARCHAR(200) | Recommendation |
| `is_eligible` | TINYINT(1) | Eligibility flag |
| `approval_confidence` | FLOAT | Confidence level |
| `ineligibility_reasons` | VARCHAR(500) | Rejection reasons |
| `created_at` | TIMESTAMP | Created timestamp |
| `updated_at` | TIMESTAMP | Updated timestamp |

**Indexes:**
- `idx_applicant_id` - On applicant_id
- `idx_credit_score` - On credit_score
- `idx_approval_status` - On approval_status
- `idx_created_at` - On created_at

---

## 🧪 Testing the Connection

### Test 1: Verify Database Connection

```python
import os
os.environ["ANTHROPIC_API_KEY"] = "your-api-key"
os.environ["DATABASE_URL"] = "mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db"

from backend.database import init_db, get_db

# Initialize database
init_db()

# Get session and test
db = next(get_db())
print("✅ Database connection successful!")
db.close()
```

### Test 2: Create a Test Record

```python
from backend.database import ApplicationRepository, get_db

db = next(get_db())

test_data = {
    'id': 'TEST-001',
    'applicant_id': 'APP-TEST-001',
    'age': 35,
    'monthly_income': 50000,
    'employment_type': 'Salaried',
    'credit_score': 720,
    'existing_liabilities': 50000,
    'location': 'Urban',
    'loan_amount': 300000,
    'tenure_months': 60,
    'interest_rate': 8.5,
    'application_date': '2026-07-02',
    'application_time': '12:00:00',
    'monthly_emi': 6500,
    'debt_to_income_ratio': 0.35,
    'loan_to_income_ratio': 0.5,
    'credit_score_category': 'Good',
    'approval_status': 'Approved',
    'approval_score': 0.85,
    'approval_recommendation': 'Approved',
    'is_eligible': 1,
    'approval_confidence': 0.87,
    'ineligibility_reasons': None,
}

record = ApplicationRepository.create(db, test_data)
print(f"✅ Record created: {record.applicant_id}")
db.close()
```

---

## 🆘 Troubleshooting

### Issue: "Connection refused"
**Solution:** Make sure MySQL server is running
```bash
sudo systemctl status mysql
# If not running:
sudo systemctl start mysql
```

### Issue: "Access denied for user 'root'"
**Solution:** Update MYSQL_ROOT_PASSWORD in setup_mysql.py
```python
MYSQL_ROOT_PASSWORD = "your_actual_root_password"
```

### Issue: "Database already exists"
**Solution:** This is normal! The script creates it if it doesn't exist, or verifies it if it does.

### Issue: "Table already exists"
**Solution:** Also normal! The script creates or verifies tables.

### Issue: "No module named 'mysql'"
**Solution:** Install MySQL packages
```bash
pip install mysql-connector-python PyMySQL
```

---

## 📌 Integration with Your Application

### In FastAPI Application

```python
from backend.database import init_db, ApplicationRepository, get_db
from sqlalchemy.orm import Session

# At application startup
@app.on_event("startup")
async def startup():
    init_db()

# In your endpoints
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
```

---

## 🔗 Connection String Formats

### For Different Hosts

**Local MySQL:**
```
mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db
```

**Remote MySQL Server:**
```
mysql+pymysql://loan_user:loan_password@192.168.1.100:3306/loan_approval_db
```

**With SSL:**
```
mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db?ssl_ca=/path/to/ca.pem
```

---

## ✅ Verification Checklist

- [ ] MySQL server installed and running
- [ ] `setup_mysql.py` script executed successfully
- [ ] Database `loan_approval_db` created
- [ ] User `loan_user` created with correct password
- [ ] Table `loan_applications` created
- [ ] Database connection test passed
- [ ] `.env` file configured with MySQL credentials
- [ ] MySQL packages installed (`pip install mysql-connector-python PyMySQL`)

---

## 📚 Useful MySQL Commands

```bash
# Connect to MySQL
mysql -h localhost -u loan_user -p
# Password: loan_password

# Inside MySQL CLI:

# List databases
SHOW DATABASES;

# Use the loan database
USE loan_approval_db;

# List tables
SHOW TABLES;

# View table structure
DESCRIBE loan_applications;

# Count records
SELECT COUNT(*) FROM loan_applications;

# View all records
SELECT * FROM loan_applications;

# View with filters
SELECT * FROM loan_applications WHERE approval_status = 'Approved';
```

---

## 🎉 You're All Set!

Your MySQL database is now configured and ready to use with your Intelligent Loan Approval System with Claude Sonnet LLM integration!

**Next Steps:**
1. Start your application
2. The LLM agents will automatically save decisions to MySQL
3. Query historical data from the database

---

**Created:** July 2, 2026  
**Database:** MySQL  
**Status:** ✅ READY FOR PRODUCTION
