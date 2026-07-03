#!/bin/bash

# Intelligent Loan Approval System - Complete Project Runner
# Starts both the FastAPI backend and Streamlit UI

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║     Intelligent Loan Approval System - Project Launcher             ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Virtual environment not found. Please run setup first.${NC}"
    exit 1
fi

# Activate virtual environment
echo -e "${YELLOW}🔧 Activating virtual environment...${NC}"
source venv/bin/activate

# Check if MySQL is running
echo -e "${YELLOW}🔍 Checking MySQL connection...${NC}"
if ! mysql -h localhost -u loan_user -ploan_password loan_approval_db -e "SELECT 1" > /dev/null 2>&1; then
    echo -e "${RED}❌ MySQL connection failed. Starting MySQL...${NC}"
    sudo systemctl start mysql
    sleep 2
fi
echo -e "${GREEN}✅ MySQL is running${NC}"

# Verify .env file
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Environment configured${NC}"

# Create logs directory if it doesn't exist
mkdir -p logs

# Kill any existing processes on ports 8000 and 8501
echo -e "${YELLOW}🔌 Cleaning up existing processes...${NC}"
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:8501 | xargs kill -9 2>/dev/null || true
sleep 1

# Start FastAPI backend
echo -e "${BLUE}"
echo "┌──────────────────────────────────────────────────────────────────────┐"
echo "│                    Starting FastAPI Backend                          │"
echo "└──────────────────────────────────────────────────────────────────────┘"
echo -e "${NC}"

cd backend
python3 api_v2.py > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"
cd ..

# Wait for backend to start
echo -e "${YELLOW}⏳ Waiting for backend to initialize...${NC}"
sleep 3

# Check if backend is running
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}❌ Backend failed to start. Check logs/backend.log${NC}"
    cat logs/backend.log
    exit 1
fi

# Test backend endpoint
echo -e "${YELLOW}🔍 Testing backend health...${NC}"
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Backend is healthy${NC}"
else
    echo -e "${YELLOW}⚠️  Backend health check pending...${NC}"
fi

# Start Streamlit UI
echo -e "${BLUE}"
echo "┌──────────────────────────────────────────────────────────────────────┐"
echo "│                    Starting Streamlit UI                             │"
echo "└──────────────────────────────────────────────────────────────────────┘"
echo -e "${NC}"

streamlit run app.py --logger.level=info > logs/streamlit.log 2>&1 &
STREAMLIT_PID=$!
echo -e "${GREEN}✅ Streamlit started (PID: $STREAMLIT_PID)${NC}"

# Wait for Streamlit to start
sleep 3

echo -e "${BLUE}"
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo -e "${GREEN}║  ✅ SYSTEM STARTED SUCCESSFULLY                             ║${NC}"
echo "║                                                                      ║"
echo -e "${YELLOW}║  📊 Backend API:      http://localhost:8000                 ║${NC}"
echo "║     • Documentation: http://localhost:8000/api/docs                ║"
echo "║     • Health Check:  http://localhost:8000/health                 ║"
echo "║                                                                      ║"
echo -e "${YELLOW}║  🎨 Streamlit UI:     http://localhost:8501                 ║${NC}"
echo "║     • Form Input: Fill the loan application form                   ║"
echo "║     • Results: AI decision will appear in the UI                   ║"
echo "║                                                                      ║"
echo "║  📋 Process IDs:                                                    ║"
echo "║     • Backend:   $BACKEND_PID                                          ║"
echo "║     • Streamlit: $STREAMLIT_PID                                         ║"
echo "║                                                                      ║"
echo -e "${YELLOW}║  📝 Logs:                                                    ║${NC}"
echo "║     • Backend:   logs/backend.log                                   ║"
echo "║     • Streamlit: logs/streamlit.log                                ║"
echo "║                                                                      ║"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════════╝${NC}"

echo -e "${GREEN}"
echo "🚀 System is running. Press Ctrl+C to stop."
echo -e "${NC}"

# Function to cleanup on exit
cleanup() {
    echo -e "${YELLOW}"
    echo "🛑 Shutting down..."
    echo -e "${NC}"

    kill $BACKEND_PID 2>/dev/null || true
    kill $STREAMLIT_PID 2>/dev/null || true

    echo -e "${GREEN}✅ System stopped${NC}"
}

# Set trap to cleanup on exit
trap cleanup EXIT INT TERM

# Keep script running
wait

