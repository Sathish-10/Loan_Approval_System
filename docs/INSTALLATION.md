# 🔧 Installation Guide

Step-by-step installation instructions for all operating systems.

## Prerequisites

- **Python 3.8 or higher**
- **pip package manager**
- **4GB RAM minimum**
- **100MB disk space**

## Check Your Python Version

```bash
python3 --version
# Output should be Python 3.8.0 or higher
```

## Installation Steps

### Step 1: Clone or Navigate to Project

```bash
# Navigate to project directory
cd Intelligent_Loan_Approval_System
```

### Step 2: Create Virtual Environment (Recommended)

**On Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On Windows PowerShell:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Upgrade pip

```bash
python3 -m pip install --upgrade pip
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed streamlit-1.28.1 pandas-2.0.3 numpy-1.24.3 ...
```

### Step 5: Verify Installation

```bash
python3 -c "import streamlit; print(f'Streamlit {streamlit.__version__} installed successfully')"
```

## Running the Application

```bash
streamlit run app.py
```

**Expected Output:**
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

Your browser should open automatically. If not, visit `http://localhost:8501`.

## Troubleshooting Installation

### Issue: Command not found - streamlit

**Solution 1**: Install with pip
```bash
pip install streamlit
```

**Solution 2**: Use Python module
```bash
python3 -m streamlit run app.py
```

### Issue: ModuleNotFoundError

**Solution**: Reinstall dependencies
```bash
pip install --upgrade -r requirements.txt
```

### Issue: Permission Denied on Linux/Mac

```bash
# Make the script executable
chmod +x app.py

# Then run
streamlit run app.py
```

### Issue: Port 8501 Already in Use

```bash
# Use a different port
streamlit run app.py --server.port 8502
```

### Issue: SSL Certificate Error

```bash
# On macOS (run this once)
/Applications/Python\ 3.x/Install\ Certificates.command
```

## Virtual Environment Management

### Activate Virtual Environment

**Linux/Mac:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

### Deactivate Virtual Environment

```bash
deactivate
```

### Delete Virtual Environment (Optional)

**Linux/Mac:**
```bash
rm -rf venv
```

**Windows:**
```bash
rmdir /s venv
```

## System-Wide Installation (Alternative)

**⚠️ Not Recommended** - Virtual environment is preferred

```bash
pip install -r requirements.txt --user
streamlit run app.py
```

## Docker Installation

### Prerequisites
- Docker installed on your system

### Step 1: Create Dockerfile

If not present, create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.headless", "true"]
```

### Step 2: Build Docker Image

```bash
docker build -t loan-approval-app .
```

### Step 3: Run Docker Container

```bash
docker run -p 8501:8501 loan-approval-app
```

Access at `http://localhost:8501`

## Cloud Deployment

### Streamlit Cloud (Easiest)

1. Push project to GitHub
2. Go to https://share.streamlit.io
3. Sign in with GitHub
4. Select your repository
5. Click "Deploy"

### AWS EC2

```bash
# Connect to EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Install Python
sudo yum install python3 -y

# Clone project
git clone your-repo-url
cd Intelligent_Loan_Approval_System

# Install dependencies
pip3 install -r requirements.txt

# Run with nohup to keep running
nohup streamlit run app.py --server.port 80 &
```

### Heroku

```bash
# Install Heroku CLI
# Create Procfile
echo "web: streamlit run app.py --server.port \$PORT --server.address 0.0.0.0" > Procfile

# Deploy
heroku login
heroku create your-app-name
git push heroku main
```

## Post-Installation Checks

### Check 1: Verify all packages installed

```bash
pip list | grep -E "streamlit|pandas|numpy|scikit-learn|plotly"
```

Expected output:
```
numpy          1.24.3
pandas         2.0.3
plotly         5.16.1
scikit-learn   1.3.0
streamlit      1.28.1
```

### Check 2: Test imports

```python
python3 << 'PYEOF'
import streamlit
import pandas
import numpy
import sklearn
import plotly
print("✅ All packages imported successfully")
PYEOF
```

### Check 3: Run test application

```bash
streamlit run app.py
# Wait for "You can now view your Streamlit app"
# Visit http://localhost:8501
# Submit a test application
# Check if it appears in View Records
```

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `No module named 'streamlit'` | Run `pip install streamlit` |
| `Port 8501 in use` | Use `--server.port 8502` |
| `Permission denied` | Use `python3 -m streamlit run app.py` |
| `Slow startup` | First run is slower; subsequent runs are faster |
| `Out of memory` | Close other applications, use virtual environment |

## Uninstallation

### Remove Virtual Environment

```bash
deactivate  # First exit the venv
rm -rf venv  # Linux/Mac
rmdir /s venv  # Windows
```

### Remove Global Installation

```bash
pip uninstall streamlit pandas numpy scikit-learn plotly python-dateutil
```

## Getting Help

- **Streamlit Issues**: https://github.com/streamlit/streamlit/issues
- **Python Issues**: https://stackoverflow.com/questions/tagged/python
- **Package Issues**: Check package documentation

---

**Next Step**: Read [QUICKSTART.md](QUICKSTART.md) to run your first application
