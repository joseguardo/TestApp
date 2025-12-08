#!/bin/bash
# Startup script for Railway deployment
# This ensures $PORT is properly expanded

# Set default port if not provided
PORT=${PORT:-8000}

echo "Starting uvicorn on port $PORT..."

# Start uvicorn with the port from environment variable
exec uvicorn app.main:app --host 0.0.0.0 --port "$PORT"
