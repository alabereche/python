#!/bin/bash
# Startup script for Python App Sandbox

set -e

echo "🚀 Starting Python App Sandbox..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if Python dependencies are installed
if ! python3 -c "import fastapi" > /dev/null 2>&1; then
    echo "📦 Installing Python dependencies..."
    python3 -m pip install -r requirements.txt
fi

# Install SDK
echo "🔧 Installing Sandbox SDK..."
python3 -m pip install -e ./sandbox_sdk/

# Create necessary directories
mkdir -p logs uploads profiles

# Start the application
echo "✅ Starting sandbox server..."
python3 main.py --host 0.0.0.0 --port 8000

echo "🎉 Sandbox is running at http://localhost:8000"