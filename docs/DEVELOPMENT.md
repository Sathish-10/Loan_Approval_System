# 📚 Development Guide

Comprehensive guide for extending and customizing the Intelligent Loan Approval System.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit UI (app.py)                    │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  Loan Application  │  View Records  │  Analytics       │ │
│  └────────────────────────────────────────────────────────┘ │
└────────┬──────────────────────────────────────────────────┬─┘
         │                                                  │
         ▼                                                  ▼
    ┌─────────────┐                               ┌──────────────┐
    │  Utils (✓)  │                               │  Models (✓)  │
    │             │◄──────────────────────────────┤              │
    │ • EMI calc  │                               │ • Predictors │
    │ • Ratios    │                               │ • Ensemble   │
    │ • Validation│                               │ • Scoring    │
    └─────────────┘                               └──────────────┘
         ▲
         │
    ┌────┴────┐
    │ Config  │
    │  (✓)    │
    └─────────┘
```

## Module Descriptions

### 1. **app.py** (Main Application)
- **Purpose**: Streamlit UI and user interaction
- **Components**:
  - Loan Application Form
  - View Records Page
  - Analytics Dashboard
- **State Management**: Session state for data persistence
- **Key Functions**:
  - Form handling and validation
  - Data filtering and export
  - Chart generation

### 2. **config.py** (Configuration)
- **Purpose**: Centralized configuration management
- **Contains**:
  - Credit score ranges
  - Eligibility criteria
  - Risk weights
  - Thresholds
- **Usage**: Import and use for customization

### 3. **utils.py** (Utility Functions)
- **Purpose**: Business logic and calculations
- **Key Functions**:
  - `calculate_emi()` - Monthly payment calculation
  - `calculate_debt_to_income()` - DTI ratio
  - `calculate_loan_to_income()` - LTI ratio
  - `calculate_approval_score()` - Scoring algorithm
  - `validate_eligibility()` - Eligibility checking

### 4. **models.py** (ML Models)
- **Purpose**: Prediction models for approval
- **Classes**:
  - `ApprovalPredictor` - Base class
  - `RulesBasedPredictor` - Rule engine
  - `ScoreBasedPredictor` - Scoring model
  - `EnsemblePredictor` - Combined model

## Customization Guide

### 1. Modifying Eligibility Criteria

Edit `config.py`:
```python
ELIGIBILITY_CRITERIA = {
    'min_credit_score': 550,      # Change minimum
    'max_debt_to_income': 0.45,   # Change max DTI
    'max_loan_to_income': 5.0,    # Change max LTI
    'min_income': 15000,           # Change min income
}
```

### 2. Adding Employment Types

Edit `config.py`:
```python
EMPLOYMENT_WEIGHTS = {
    'Salaried': 1.0,
    'Self-Employed': 0.85,
    'Government': 1.1,  # Add this
    'Contractor': 0.80, # Add this
}
```

Then update `app.py` form:
```python
employment_type = st.selectbox(
    "Employment Type",
    ["Salaried", "Self-Employed", "Business Owner", 
     "Freelancer", "Retired", "Government", "Contractor"],
)
```

### 3. Custom Validation Rules

Add to `utils.py`:
```python
def validate_custom_rules(application_data):
    """Custom validation logic."""
    issues = []
    
    if application_data.get('age') < 25:
        issues.append("Age must be at least 25")
    
    return issues
```

Update `validate_eligibility()` to call new function.

### 4. Adding New Fields

Example: Add "Experience Years"

**Step 1**: Update form in `app.py`:
```python
experience = st.number_input(
    "Years of Experience",
    min_value=0,
    max_value=50,
    step=1
)
```

**Step 2**: Add to application data:
```python
application = {
    'Years of Experience': experience,
    # ... other fields
}
```

**Step 3**: Use in calculations (update `utils.py`):
```python
def calculate_approval_score(application_data):
    # ... existing code
    experience_factor = min(application_data.get('experience', 0) / 10, 1.0) * 0.05
    score += experience_factor
```

### 5. Database Integration

Replace session state with database:

**Create `database.py`:**
```python
import sqlite3

class LoanDatabase:
    def __init__(self, db_path='loans.db'):
        self.conn = sqlite3.connect(db_path)
        self.create_table()
    
    def create_table(self):
        self.conn.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id TEXT PRIMARY KEY,
                applicant_id TEXT,
                age INTEGER,
                income REAL,
                credit_score INTEGER,
                loan_amount REAL,
                status TEXT,
                created_at TIMESTAMP
            )
        ''')
        self.conn.commit()
    
    def save_application(self, app_data):
        self.conn.execute(
            'INSERT INTO applications VALUES (?, ?, ...)',
            (app_data['id'], app_data['applicant_id'], ...)
        )
        self.conn.commit()
    
    def get_applications(self):
        cursor = self.conn.execute('SELECT * FROM applications')
        return cursor.fetchall()
```

Update `app.py`:
```python
from database import LoanDatabase

db = LoanDatabase()

if submit_button:
    # ... validation
    db.save_application(application)
    records_df = pd.DataFrame(db.get_applications())
```

### 6. Adding ML Model

Create `ml_model.py`:
```python
from sklearn.ensemble import RandomForestClassifier
import pickle

class LoanApprovalModel:
    def __init__(self):
        self.model = None
    
    def train(self, X, y):
        self.model = RandomForestClassifier()
        self.model.fit(X, y)
    
    def predict(self, X):
        return self.model.predict_proba(X)[:, 1]
    
    def save(self, path):
        pickle.dump(self.model, open(path, 'wb'))
    
    def load(self, path):
        self.model = pickle.load(open(path, 'rb'))
```

Update `app.py`:
```python
from ml_model import LoanApprovalModel

model = LoanApprovalModel()
model.load('models/loan_model.pkl')

if submit_button:
    # ... existing code
    features = prepare_features(application)
    approval_prob = model.predict(features)[0]
    st.metric("AI Approval Probability", f"{approval_prob:.1%}")
```

### 7. Email Notifications

Add `notifications.py`:
```python
import smtplib
from email.mime.text import MIMEText

def send_approval_email(applicant_email, status):
    sender = "noreply@loanapp.com"
    subject = f"Loan Application {status}"
    
    message = MIMEText(f"Your application has been {status}")
    message['Subject'] = subject
    
    # Configure your email service
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.send_message(message)
    server.quit()
```

Update `app.py`:
```python
from notifications import send_approval_email

if submit_button:
    # ... save application
    send_approval_email(email, "Received")
    st.success("Application submitted & confirmation email sent")
```

## Testing

### Unit Tests

Create `test_utils.py`:
```python
import unittest
from utils import calculate_emi, validate_eligibility

class TestUtils(unittest.TestCase):
    def test_emi_calculation(self):
        emi = calculate_emi(500000, 8.5, 60)
        self.assertAlmostEqual(emi, 10224, delta=1)
    
    def test_eligibility_validation(self):
        app = {
            'credit_score': 700,
            'income': 50000,
            'debt_to_income': 0.30,
            'loan_to_income': 2.0
        }
        is_eligible, issues = validate_eligibility(app)
        self.assertTrue(is_eligible)
```

Run tests:
```bash
python -m unittest test_utils.py
```

## Deployment

### Local Deployment
```bash
streamlit run app.py
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

Build and run:
```bash
docker build -t loan-app .
docker run -p 8501:8501 loan-app
```

### Cloud Deployment

**Streamlit Cloud**:
1. Push to GitHub
2. Connect at https://share.streamlit.io
3. Deploy directly from repo

**AWS/Azure/GCP**:
- Containerize with Docker
- Use managed container services (ECS, App Engine, Container Instances)
- Set up load balancing and auto-scaling

## Performance Optimization

### 1. Caching

Add to `app.py`:
```python
@st.cache_data
def load_historical_data():
    return pd.read_csv('data/historical.csv')

@st.cache_resource
def load_ml_model():
    return LoanApprovalModel().load('model.pkl')
```

### 2. Lazy Loading

```python
if st.checkbox("Show Advanced Analytics"):
    # Only load heavy computations if user wants them
    expensive_result = perform_heavy_computation()
```

### 3. Data Optimization

```python
# Convert to efficient dtypes
df['age'] = df['age'].astype('int16')
df['income'] = df['income'].astype('float32')
```

## Security Considerations

1. **Input Validation**: Always validate user inputs
2. **Secrets Management**: Use `.streamlit/secrets.toml`
3. **SQL Injection Prevention**: Use parameterized queries
4. **Authentication**: Add user login
5. **Data Encryption**: Encrypt sensitive fields in database

## Monitoring & Logging

Add `logging_config.py`:
```python
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)
```

## Contributing

1. Create feature branch
2. Make changes
3. Test thoroughly
4. Submit pull request
5. Get code review

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Slow form submission | Add caching with `@st.cache_data` |
| Memory errors | Optimize dataframe dtypes, use chunking |
| Model crashes | Add error handling, validate inputs |
| Database errors | Check connections, add retry logic |

---

**Version**: 1.0.0  
**Last Updated**: 2026-07-01
