#!/bin/bash

# Startup script for the Multi-Agent Brain System

echo "Starting Multi-Agent Brain System..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Check if .env is configured
if grep -q "your_google_api_key_here" .env; then
    echo "WARNING: Please configure your .env file with actual API keys!"
    echo "Edit .env and add your GOOGLE_API_KEY and PINECONE_API_KEY"
    echo ""
    read -p "Press Enter to continue anyway (server will start but may not work properly)..."
fi

# Start the server
echo "Starting FastAPI server..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
