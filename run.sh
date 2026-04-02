#!/usr/bin/env bash
set -e

echo "============================================"
echo " TerraLift - Starting..."
echo "============================================"

echo "Installing dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "Starting TerraLift server..."
echo ""
echo "  Open your browser to: http://localhost:8000"
echo "  Press Ctrl+C to stop."
echo ""

python -m uvicorn main:app --reload --port 8000
