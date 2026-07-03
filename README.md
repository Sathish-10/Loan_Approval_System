# 🏦 Intelligent Loan Approval System

A Streamlit-based AI application for assessing and managing loan applications with intelligent eligibility evaluation.

## Features

### ✨ Core Features
- **Loan Application Form** - Comprehensive form with all required financial parameters
- **Real-time Calculations** - Automatic EMI and financial ratio calculations
- **Application Records** - View and filter submitted applications
- **Analytics Dashboard** - Visual analytics and insights on loan applications

### 📋 Input Parameters Supported

#### Applicant Information
- **Applicant ID** - Unique identifier for each applicant
- **Age** - Applicant age (18-100 years)
- **Monthly Income** - Primary income in Indian Rupees
- **Employment Type** - Salaried, Self-Employed, Business Owner, Freelancer, or Retired

#### Credit & Financial Information
- **Credit Score** - CIBIL/Equifax score (300-900)
- **Existing Liabilities** - Outstanding loans and liabilities
- **Location** - Urban, Semi-Urban, or Rural

#### Loan Details
- **Loan Amount** - Requested loan in Indian Rupees
- **Loan Tenure** - Repayment period in months (1-360)
- **Interest Rate** - Expected annual interest rate

#### Application Metadata
- **Application Date** - Date of application
- **Application Time** - Time of application
- **Timestamp** - Combined datetime

### 📊 Calculated Metrics
- **Debt-to-Income Ratio** - Total monthly debt obligations / monthly income
- **Loan-to-Income Ratio** - Total loan amount / annual income
- **Monthly EMI** - Estimated monthly loan payment

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone or navigate to the project directory**
```bash
cd /path/to/Intelligent_Loan_Approval_System
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

## Running the Application

```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Application Structure

### Pages

#### 1. **Loan Application**
- Form for submitting new loan applications
- Real-time validation and calculations
- Application summary on submission

#### 2. **View Records**
- List all submitted applications
- Filter by employment type, location, and credit score
- Download records as CSV

#### 3. **Analytics Dashboard**
- Statistical summaries
- Distribution charts by employment type and location
- Credit score distribution
- Loan vs Income scatter plot
- Detailed metrics (mean, min, max)

## Features in Detail

### Real-time Calculations
The application automatically calculates:
- **Monthly EMI** using standard amortization formula
- **Debt-to-Income Ratio** including existing liabilities
- **Loan-to-Income Ratio** for quick risk assessment

### Data Validation
- Applicant ID is mandatory
- Income must be positive
- Loan amount must be positive
- Age within valid range
- All financial values are validated

### User Interface
- Clean, professional design
- Responsive layout for different screen sizes
- Color-coded metrics and status messages
- Intuitive navigation between pages

## Configuration

Edit `config.py` to customize:
- Credit score ranges
- Eligibility criteria
- Employment type risk weights
- Location risk factors
- Age-based risk adjustments
- Approval score thresholds

## Data Storage

Currently, the application stores data in session state (in-memory). For production use, you can:
- Connect to a database (PostgreSQL, MySQL, etc.)
- Use CSV/Parquet file storage
- Integrate with cloud storage services

## Future Enhancements

- [ ] Machine learning model integration for approval prediction
- [ ] Database backend for persistent storage
- [ ] User authentication and role-based access
- [ ] Email notifications for application status
- [ ] Advanced reporting and compliance features
- [ ] Mobile app version
- [ ] Integration with credit bureau APIs

## Project Structure

```
Intelligent_Loan_Approval_System/
├── app.py                 # Main Streamlit application
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## Requirements

See `requirements.txt` for complete list:
- streamlit==1.28.1
- pandas==2.0.3
- numpy==1.24.3
- scikit-learn==1.3.0
- plotly==5.16.1
- python-dateutil==2.8.2

## Usage Examples

### Submitting a Loan Application
1. Navigate to "Loan Application" page
2. Fill in applicant information
3. Enter credit score and financial details
4. Select loan terms
5. Click "Submit Application"
6. View application summary

### Viewing and Filtering Records
1. Go to "View Records" page
2. View statistics at the top
3. Use filters to narrow down records
4. Download filtered data as CSV

### Analyzing Applications
1. Navigate to "Analytics Dashboard"
2. View key metrics
3. Explore distribution charts
4. Check detailed statistics table

## Troubleshooting

### Port Already in Use
If port 8501 is in use, run:
```bash
streamlit run app.py --server.port 8502
```

### Module Not Found Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt --upgrade
```

### Data Not Persisting
Current version uses session state. Refresh clears data.
For persistent storage, implement database backend.

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check the Streamlit documentation:
- [Streamlit Docs](https://docs.streamlit.io)
- [Streamlit Community](https://discuss.streamlit.io)

---

**Version**: 1.0.0  
**Last Updated**: 2026-07-01  
**Author**: AI Assistant
