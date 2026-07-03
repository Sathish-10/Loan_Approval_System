# 🚀 Quick Start Guide

Get the Intelligent Loan Approval System up and running in 5 minutes!

## Step 1: Installation (1 minute)

```bash
# Navigate to project directory
cd Intelligent_Loan_Approval_System

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Run the Application (30 seconds)

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` automatically.

## Step 3: Submit Your First Loan Application (2 minutes)

1. **Default Page**: You'll be on the "Loan Application" page
2. **Fill the Form**:
   - Applicant ID: `APP001` (required)
   - Age: `35`
   - Monthly Income: `₹75,000`
   - Employment Type: `Salaried`
   - Credit Score: `720`
   - Existing Liabilities: `₹500,000`
   - Location: `Urban`
   - Loan Amount: `₹500,000`
   - Loan Tenure: `60` months
   - Interest Rate: `8.5%`
   - Application Date: Today (auto-filled)
   - Application Time: Current time (auto-filled)

3. **View Results**:
   - Auto-calculated metrics appear below the form:
     - ✅ Debt-to-Income Ratio: ~13.37%
     - ✅ Loan-to-Income Ratio: ~66.67%
     - ✅ Monthly EMI: ~10,224

4. **Submit**: Click "✅ Submit Application"
5. **View Summary**: Application data appears below the form

## Step 4: Explore Records (1 minute)

1. **Navigate**: Click "View Records" in the sidebar
2. **View Statistics**: See key metrics at the top
3. **Filter Data**:
   - Select employment types
   - Choose locations
   - Adjust credit score slider
4. **Download**: Click "📥 Download as CSV" to export data

## Step 5: View Analytics (1 minute)

1. **Navigate**: Click "Analytics" in the sidebar
2. **Explore Charts**:
   - Distribution by employment type
   - Location breakdown
   - Credit score histogram
   - Loan vs Income relationship
3. **View Detailed Stats**: Scroll down for comprehensive statistics

## Test Data Examples

### High-Risk Applicant
```
Applicant ID: APP_HIGH_RISK
Age: 25
Monthly Income: ₹30,000
Credit Score: 450
Loan Amount: ₹800,000
Tenure: 72 months
```

### Low-Risk Applicant
```
Applicant ID: APP_LOW_RISK
Age: 42
Monthly Income: ₹150,000
Credit Score: 800
Loan Amount: ₹500,000
Tenure: 60 months
```

### Middle-Range Applicant
```
Applicant ID: APP_NORMAL
Age: 35
Monthly Income: ₹75,000
Credit Score: 700
Loan Amount: ₹400,000
Tenure: 48 months
```

## Keyboard Shortcuts

- **R**: Rerun the app (Ctrl+R on Windows)
- **C**: Clear cache
- **Q**: Quit app

## Common Tasks

### How to Reset Form
Click the "🔄 Reset Form" button to clear all fields

### How to Submit Multiple Applications
Each form submission works independently. Just fill and submit again.

### How to Filter by Credit Score
1. Go to "View Records"
2. Use the "Minimum Credit Score" slider
3. Drag to set minimum threshold

### How to Check Calculated Metrics
Metrics auto-calculate as you enter values:
- EMI updates when loan amount, tenure, or rate changes
- DTI updates when income or liabilities change
- LTI updates when loan amount or income changes

## Troubleshooting

### App Won't Start
```bash
# Check if Streamlit is installed
python3 -m pip list | grep streamlit

# If not, install it
python3 -m pip install streamlit
```

### Port 8501 Already in Use
```bash
streamlit run app.py --server.port 8502
```

### Missing Data After Refresh
Session data is cleared on page refresh. For persistent storage, the backend would need database integration.

## Next Steps

✅ **After familiarizing yourself with the UI:**

1. **Integrate ML Model** - Add approval prediction model
2. **Add Database** - Store applications persistently
3. **User Authentication** - Add login/role-based access
4. **Email Notifications** - Send status updates to applicants
5. **Advanced Reports** - Generate PDF/compliance reports

## File Structure

```
Intelligent_Loan_Approval_System/
├── app.py              ← Main Streamlit app
├── config.py           ← Configuration settings
├── utils.py            ← Utility functions
├── requirements.txt    ← Dependencies
├── README.md           ← Full documentation
└── QUICKSTART.md       ← This file
```

## Getting Help

**For Streamlit issues:**
- [Streamlit Docs](https://docs.streamlit.io)
- [Streamlit Community](https://discuss.streamlit.io)

**For Python issues:**
- [Python Docs](https://docs.python.org)
- [Stack Overflow](https://stackoverflow.com)

---

**Ready to go?** Run `streamlit run app.py` now! 🚀
