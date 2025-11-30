#!/bin/bash

# Start the FastAPI server
# This script activates the virtual environment (if present) and runs the API server

echo "Starting Multi-AI Orchestrium API Server..."
echo "Docs available at: http://localhost:8000/docs"

# Check for python3
if command -v python3 &>/dev/null; then
    PYTHON_CMD=python3
else
    PYTHON_CMD=python
fi

# Run uvicorn
$PYTHON_CMD -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
