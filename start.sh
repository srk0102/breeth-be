#!/bin/bash

# Quick start script for Breeth AI Backend
# Activates venv and starts the server

set -e

echo "🚀 Starting Breeth AI Backend..."
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "   Run setup.sh first: ./setup.sh"
    exit 1
fi

# Activate venv
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚠️  Warning: .env file not found!"
    echo "   The server will run in Simple Agent mode (no AI)"
    echo "   To enable full AI features, create .env with OPENAI_API_KEY"
    echo ""
fi

# Start server
echo "🎬 Starting server..."
echo ""
python server.py

