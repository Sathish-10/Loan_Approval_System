# Database Persistence Guide

**Version**: 5.0.0  
**Last Updated**: July 2, 2026  
**Status**: ✅ Production Ready

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Database Setup](#database-setup)
3. [Starting with Database](#starting-with-database)
4. [API Endpoints](#api-endpoints)
5. [Data Schema](#data-schema)
6. [Query Examples](#query-examples)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)

---

## Overview

The Intelligent Loan Approval System now includes **persistent database storage** using MySQL. All loan applications and their decisions are automatically saved to the database for:

- ✅ **Permanent Record**: Data survives system restarts
- ✅ **Easy Retrieval**: Query applications by ID or filters
- ✅ **Analytics**: Built-in statistics and reporting
- ✅ **Audit Trail**: Timestamp tracking for compliance

### Key Features

| Feature | Description |
|---------|-------------|
| **Automatic Storage** | Every application is saved to MySQL |
| **Data Persistence** | Data survives backend restart |
| **Full CRUD** | Create, Read, Update, Delete operations |
| **Filtering** | Query by status, employment, location, etc. |
| **Statistics** | Automatic analytics and reporting |
| **Transactions** | Database transactions ensure data integrity |

---

## Database Setup

### Prerequisites

- MySQL 8.0+
- Python 3.8+
- MySQL connection details in `.env`

### Automatic Setup

The system automatically creates the database and tables on first run:

```bash
bash scripts/start_system_with_db.sh
```

### Manual Setup

```sql
-- Create database
CREATE DATABASE IF NOT EXISTS loan_approval_db;

-- Create user
CREATE USER IF NOT EXISTS 'loan_user'@'localhost' 
IDENTIFIED BY 'loan_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON loan_approval_db.* 
TO 'loan_user'@'localhost';

FLUSH PRIVILEGES;
```

### Configuration (.env)

```bash
# MySQL Configuration
DATABASE_URL="mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db"
DB_HOST="localhost"
DB_PORT="3306"
DB_NAME="loan_approval_db"
DB_USER="loan_user"
DB_PASSWORD="loan_password"
```

---

## Starting with Database

### Quick Start (Recommended)

```bash
bash scripts/start_system_with_db.sh
```

This script:
- ✓ Creates virtual environment
- ✓ Checks MySQL connection
- ✓ Starts backend with database persistence
- ✓ Starts web UI
- ✓ Shows database statistics

### Manual Start

```bash
# Activate environment
source venv/bin/activate

# Start backend with database
python3 backend/main_with_db.py

# In another terminal
python3 web_server_main.py
```

### Access Points

- **Web UI**: http://localhost:3000
- **API Documentation**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/api/health

---

## API Endpoints

### Create Application (with automatic storage)

```bash
POST /api/applications
Content-Type: application/json

{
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
}
```

**Response** (now includes database info):

```json
{
  "applicant_id": "APP001",
  "approval_decision": {
    "status": "Approved",
    "score": 0.22,
    "confidence": 0.92,
    "recommendation": "..."
  },
  "metrics": {
    "monthly_emi": 6154.96,
    "debt_to_income_ratio": 28.98,
    "loan_to_income_ratio": 50.0,
    "credit_score_category": "Excellent"
  },
  "database": {
    "id": "APP001",
    "stored_at": "2026-07-02T11:41:35",
    "persisted": true
  }
}
```

### Get Application by ID

```bash
GET /api/applications/{applicant_id}
```

**Example**:

```bash
curl http://localhost:8000/api/applications/APP001
```

**Response**:

```json
{
  "success": true,
  "data": {
    "id": "APP001",
    "applicant_id": "APP001",
    "age": 35,
    "credit_score": 750,
    "approval_status": "Approved",
    "approval_score": 0.22,
    "approval_confidence": 0.92,
    "created_at": "2026-07-02T11:41:35",
    "updated_at": "2026-07-02T11:41:35",
    ...
  }
}
```

### List All Applications

```bash
GET /api/applications?skip=0&limit=10
```

**Query Parameters**:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `skip` | Number of records to skip | `0` |
| `limit` | Number of records to return | `10` |
| `status` | Filter by approval status | `Approved` |
| `employment_type` | Filter by employment | `Salaried` |
| `location` | Filter by location | `Urban` |

**Example with Filters**:

```bash
curl "http://localhost:8000/api/applications?status=Approved&employment_type=Salaried&limit=20"
```

**Response**:

```json
{
  "success": true,
  "total": 45,
  "skip": 0,
  "limit": 10,
  "count": 10,
  "data": [
    {
      "applicant_id": "APP001",
      "approval_status": "Approved",
      ...
    },
    ...
  ]
}
```

### Update Application

```bash
PUT /api/applications/{applicant_id}
Content-Type: application/json

{
  "approval_status": "Approved",
  "approval_confidence": 0.95
}
```

### Delete Application

```bash
DELETE /api/applications/{applicant_id}
```

**Response**:

```json
{
  "success": true,
  "message": "Application 'APP001' deleted successfully"
}
```

### Get Statistics

```bash
GET /api/stats
```

**Response**:

```json
{
  "success": true,
  "data": {
    "total_applications": 45,
    "avg_credit_score": 720,
    "avg_income": 48500,
    "avg_loan_amount": 350000,
    "avg_debt_to_income_ratio": 0.35,
    "total_loan_volume": 15750000,
    "approval_rate": 71.5
  }
}
```

### Get Approval Rate Analytics

```bash
GET /api/analytics/approval-rate
```

**Response**:

```json
{
  "success": true,
  "data": {
    "total": 45,
    "approved": 32,
    "rejected": 8,
    "conditional": 5,
    "approval_rate": 71.11
  }
}
```

---

## Data Schema

### loan_applications Table

| Column | Type | Description |
|--------|------|-------------|
| `id` | VARCHAR(50) | Primary key, applicant ID |
| `applicant_id` | VARCHAR(50) | Unique applicant identifier |
| `age` | INT | Applicant age |
| `monthly_income` | FLOAT | Monthly income in rupees |
| `employment_type` | VARCHAR(50) | Employment type |
| `credit_score` | INT | Credit score (300-900) |
| `existing_liabilities` | FLOAT | Existing monthly liabilities |
| `location` | VARCHAR(50) | Location (Urban/Semi-Urban/Rural) |
| `loan_amount` | FLOAT | Requested loan amount |
| `tenure_months` | INT | Loan tenure in months |
| `interest_rate` | FLOAT | Interest rate % |
| `application_date` | VARCHAR(10) | Application date (YYYY-MM-DD) |
| `application_time` | VARCHAR(8) | Application time (HH:MM:SS) |
| `monthly_emi` | FLOAT | Calculated monthly EMI |
| `debt_to_income_ratio` | FLOAT | Calculated DTI ratio |
| `loan_to_income_ratio` | FLOAT | Calculated LTI ratio |
| `credit_score_category` | VARCHAR(20) | Category (Excellent/Good/Fair/Poor) |
| `approval_status` | VARCHAR(30) | Decision (Approved/Rejected/etc.) |
| `approval_score` | FLOAT | Risk score (0-1) |
| `approval_recommendation` | VARCHAR(200) | Recommendation text |
| `is_eligible` | INT | Boolean (0/1) |
| `approval_confidence` | FLOAT | Confidence level (0-1) |
| `ineligibility_reasons` | VARCHAR(500) | JSON string of reasons |
| `created_at` | DATETIME | Record creation timestamp |
| `updated_at` | DATETIME | Last update timestamp |

---

## Query Examples

### Direct MySQL Queries

**View all applications**:

```sql
SELECT applicant_id, approval_status, credit_score, 
       monthly_income, approval_confidence 
FROM loan_applications 
ORDER BY created_at DESC;
```

**Get approval statistics**:

```sql
SELECT approval_status, COUNT(*) as count 
FROM loan_applications 
GROUP BY approval_status;
```

**Get high-value applications**:

```sql
SELECT applicant_id, loan_amount, approval_status 
FROM loan_applications 
WHERE loan_amount > 500000 
ORDER BY loan_amount DESC;
```

**Get applications by employment type**:

```sql
SELECT applicant_id, employment_type, approval_status, 
       monthly_income, credit_score 
FROM loan_applications 
WHERE employment_type = 'Self-Employed' 
ORDER BY credit_score DESC;
```

**Average metrics by location**:

```sql
SELECT location, COUNT(*) as count,
       AVG(credit_score) as avg_credit,
       AVG(monthly_income) as avg_income,
       AVG(loan_amount) as avg_loan
FROM loan_applications 
GROUP BY location;
```

---

## Advanced Features

### Filtering Examples

**Get only approved applications**:

```bash
curl "http://localhost:8000/api/applications?status=Approved"
```

**Get applications with specific criteria**:

```bash
curl "http://localhost:8000/api/applications?status=Approved&employment_type=Salaried&location=Urban"
```

**Pagination**:

```bash
# First 10 records
curl "http://localhost:8000/api/applications?skip=0&limit=10"

# Next 10 records
curl "http://localhost:8000/api/applications?skip=10&limit=10"
```

### Data Migration

**Migrate from in-memory to database**:

```python
from backend.database import migrate_to_db
from backend.main import applications_storage

# Migrate all in-memory applications
migrate_to_db(applications_storage)
```

### Backup & Export

**Export to CSV**:

```sql
SELECT * FROM loan_applications
INTO OUTFILE '/tmp/applications_backup.csv'
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n';
```

---

## Troubleshooting

### Issue: MySQL Connection Failed

**Error**: `mysql+pymysql://loan_user:loan_password@localhost:3306/loan_approval_db`

**Solutions**:

1. Check MySQL is running:
   ```bash
   sudo systemctl status mysql
   ```

2. Verify database exists:
   ```bash
   mysql -u root -p -e "SHOW DATABASES;"
   ```

3. Check user permissions:
   ```bash
   mysql -u root -p loan_approval_db -e "SELECT 1;"
   ```

### Issue: Table Not Created

**Error**: `Table 'loan_applications' doesn't exist`

**Solution**:

```bash
python3 -c "from backend.database import init_db; init_db()"
```

### Issue: Duplicate Application ID

**Error**: `Applicant ID 'APP001' already exists in database`

**Solution**: Use unique applicant IDs or delete existing record:

```bash
DELETE FROM loan_applications WHERE applicant_id = 'APP001';
```

### Issue: Performance Degradation

**For large datasets** (> 100k records):

1. Add indexes:

   ```sql
   CREATE INDEX idx_status ON loan_applications(approval_status);
   CREATE INDEX idx_employment ON loan_applications(employment_type);
   CREATE INDEX idx_created ON loan_applications(created_at);
   ```

2. Use pagination with smaller limits
3. Archive old records to separate table

### Issue: Out of Memory

**Error**: Backend crashes with large result set

**Solution**: Use pagination and limits:

```bash
curl "http://localhost:8000/api/applications?limit=50"
```

---

## Best Practices

### ✅ DO

- ✓ Use unique applicant IDs
- ✓ Paginate large result sets
- ✓ Filter data server-side, not client-side
- ✓ Backup database regularly
- ✓ Use connection pooling (default: enabled)

### ❌ DON'T

- ✗ Run queries on millions of records without indexes
- ✗ Use production credentials in code
- ✗ Fetch all data without pagination
- ✗ Update/delete without where clause
- ✗ Store sensitive data in plain text

---

## Performance Metrics

**Tested with 1000 applications**:

| Operation | Time | Notes |
|-----------|------|-------|
| Create app | ~50ms | With database save |
| Get by ID | ~5ms | Indexed query |
| List (limit 10) | ~10ms | With pagination |
| Update app | ~15ms | With transaction |
| Statistics | ~100ms | Aggregation query |

---

## See Also

- [README.md](../README.md) - Main documentation
- [QUICKSTART.md](../QUICKSTART.md) - Getting started
- [API Documentation](../docs/API_REFERENCE.md) - Full API reference
