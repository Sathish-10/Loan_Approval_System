#!/bin/bash

# Quick Run Script for Intelligent Loan Approval System
# This script starts all services in background

echo "🚀 Starting Intelligent Loan Approval System..."
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Create it with: python3 -m venv venv"
    exit 1
fi

# Activate venv
source venv/bin/activate

echo "✅ Virtual environment activated"
echo ""

# Function to start service in background
start_service() {
    local name=$1
    local port=$2
    local command=$3
    
    echo "🔄 Starting $name (Port $port)..."
    eval "$command" &
    SERVICE_PID=$!
    echo "   PID: $SERVICE_PID"
}

# Start all services
cd backend

start_service "Profile Agent" 8001 "python mcp_server.py"
sleep 2

start_service "Risk Agent" 8002 "python risk_analysis_mcp_server.py"
sleep 2

start_service "Decision Agent" 8003 "python decision_mcp_server.py"
sleep 2

start_service "Orchestrator" 8004 "python notification_system_mcp_server.py"
sleep 2

cd ..

start_service "Main Backend" 8000 "python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000"
sleep 2

start_service "Streamlit UI" 8501 "streamlit run app.py --server.port 8501"

echo ""
echo "✅ All services started!"
echo ""
echo "📍 Access Points:"
echo "   • Streamlit UI: http://localhost:8501"
echo "   • Main Backend API: http://localhost:8000/docs"
echo "   • Profile Agent: http://localhost:8001/docs"
echo "   • Risk Agent: http://localhost:8002/docs"
echo "   • Decision Agent: http://localhost:8003/docs"
echo "   • Orchestrator: http://localhost:8004/docs"
echo ""
echo "⏹️  To stop all services: pkill -f 'python\|streamlit'"
echo ""
