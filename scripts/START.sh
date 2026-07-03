#!/bin/bash

# Intelligent Loan Approval System - Quick Start Script

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo "║       🏦 Intelligent Loan Approval System - Starting               ║"
echo "║                                                                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Virtual environment not found${NC}"
    exit 1
fi

# Activate venv
source venv/bin/activate

# Kill any existing processes
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
lsof -ti:8080 | xargs kill -9 2>/dev/null || true
sleep 1

# Create logs directory
mkdir -p logs

# Start Backend API
echo -e "${YELLOW}🚀 Starting FastAPI Backend...${NC}"
python3 backend/api_v2.py > logs/backend.log 2>&1 &
BACKEND_PID=$!
sleep 4
echo -e "${GREEN}✅ Backend started (PID: $BACKEND_PID)${NC}"

# Start Web UI Server
echo -e "${YELLOW}🚀 Starting Web UI Server...${NC}"
python3 web_server.py > logs/web_server.log 2>&1 &
WEB_PID=$!
sleep 2
echo -e "${GREEN}✅ Web UI server started (PID: $WEB_PID)${NC}"

echo -e "${BLUE}"
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                                                                    ║"
echo -e "${GREEN}║              ✅ SYSTEM STARTED SUCCESSFULLY                    ║${NC}"
echo "║                                                                    ║"
echo -e "${YELLOW}║  🌐 Web UI:     http://localhost:8080/ui.html               ║${NC}"
echo "║  📊 Backend:    http://localhost:8000                             ║"
echo "║  📝 API Docs:   http://localhost:8000/api/docs                   ║"
echo "║                                                                    ║"
echo -e "${YELLOW}║  📋 Logs:                                                    ║${NC}"
echo "║     • Backend:   tail -f logs/backend.log                         ║"
echo "║     • Web UI:    tail -f logs/web_server.log                      ║"
echo "║                                                                    ║"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════════╝${NC}"

echo ""
echo -e "${GREEN}🎯 QUICK START:${NC}"
echo "   1. Open browser: ${YELLOW}http://localhost:8080/ui.html${NC}"
echo "   2. Fill in the loan application form"
echo "   3. Click 'Get AI Decision 🤖'"
echo "   4. Claude Sonnet will analyze and return a decision!"
echo ""
echo -e "${YELLOW}⚠️  First request may take 30-60 seconds as Claude analyzes the application${NC}"
echo ""
echo "Press Ctrl+C to stop the system"
echo ""

# Keep script running
wait_for_interrupt() {
    while true; do
        sleep 1
    done
}

trap "echo -e '\n${YELLOW}🛑 Shutting down...${NC}'; kill $BACKEND_PID $WEB_PID 2>/dev/null; echo -e '${GREEN}✅ System stopped${NC}'; exit 0" EXIT INT TERM

wait_for_interrupt
