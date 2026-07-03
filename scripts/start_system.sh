#!/bin/bash

#  ===========================================================================
# Intelligent Loan Approval System - Start Script
# Starts backend API and web UI
# ===========================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo ""
echo "========================================================================="
echo "Intelligent Loan Approval System v4.0.0"
echo "========================================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install requirements if needed
if [ ! -f "venv/.requirements_installed" ]; then
    echo -e "${YELLOW}Installing dependencies...${NC}"
    if [ -f "backend/requirements.txt" ]; then
        pip install -q -r backend/requirements.txt
    fi
    if [ -f "requirements.txt" ]; then
        pip install -q -r requirements.txt
    fi
    touch venv/.requirements_installed
    echo -e "${GREEN}✓ Dependencies installed${NC}"
fi

# Stop any running servers on ports 8000 and 3000
echo -e "${YELLOW}Cleaning up old processes...${NC}"
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:3000 | xargs kill -9 2>/dev/null || true
sleep 1

# Create logs directory if it doesn't exist
mkdir -p logs

# Start backend
echo -e "${YELLOW}Starting backend API (port 8000)...${NC}"
python3 backend/main.py > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"
sleep 3

# Check if backend started successfully
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}✗ Backend failed to start${NC}"
    tail -20 logs/backend.log
    exit 1
fi

# Start web server
echo -e "${YELLOW}Starting web server (port 3000)...${NC}"
python3 web_server_main.py > logs/web_server.log 2>&1 &
WEB_PID=$!
echo "Web Server PID: $WEB_PID"
sleep 2

# Verify services are running
echo ""
echo -e "${YELLOW}Verifying services...${NC}"
if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend API is running${NC}"
else
    echo -e "${RED}✗ Backend API is not responding${NC}"
    exit 1
fi

if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Web Server is running${NC}"
else
    echo -e "${RED}✗ Web Server is not responding${NC}"
    exit 1
fi

echo ""
echo "========================================================================="
echo -e "${GREEN}✓ System Started Successfully${NC}"
echo "========================================================================="
echo ""
echo "Access the application:"
echo "  Web UI: http://localhost:3000"
echo "  API Docs: http://localhost:8000/api/docs"
echo "  Health Check: http://localhost:8000/api/health"
echo ""
echo "To stop the system, press Ctrl+C"
echo "========================================================================="
echo ""

# Wait for processes
wait $BACKEND_PID $WEB_PID
