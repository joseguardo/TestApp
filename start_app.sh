#!/bin/bash

# Start both backend and frontend for PowerPoint Generation App

echo "============================================"
echo "  PowerPoint Generation App - Launcher"
echo "============================================"
echo ""

# Function to cleanup background processes on exit
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    wait $BACKEND_PID $FRONTEND_PID 2>/dev/null
    echo "Application stopped."
    exit 0
}

# Trap Ctrl+C and call cleanup
trap cleanup SIGINT SIGTERM

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Start Backend
echo "Starting Backend (FastAPI)..."
cd "$SCRIPT_DIR/backend"
uvicorn app.main:app --reload --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "✓ Backend started (PID: $BACKEND_PID) - Logs: backend.log"
echo "  URL: http://localhost:8000"
echo "  Docs: http://localhost:8000/docs"
echo ""

# Wait a moment for backend to initialize
sleep 2

# Start Frontend
echo "Starting Frontend (React + Vite)..."
cd "$SCRIPT_DIR/frontend"
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✓ Frontend started (PID: $FRONTEND_PID) - Logs: frontend.log"
echo "  URL: http://localhost:5173"
echo ""

echo "============================================"
echo "  Application is running!"
echo "============================================"
echo ""
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both services"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
