#!/bin/bash

# Intelligent Loan Approval System - Run Script

echo "🏦 Starting Intelligent Loan Approval System..."
echo "================================================"

# Activate virtual environment
source venv/bin/activate

# Run the Streamlit app
echo "✅ Virtual environment activated"
echo "✅ Starting Streamlit application..."
echo ""
echo "🌐 The app will open in your browser at: http://localhost:8501"
echo "📝 Press Ctrl+C to stop the server"
echo ""

streamlit run app.py
