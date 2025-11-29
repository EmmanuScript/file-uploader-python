#!/bin/bash

# Task Management API - Quick Setup Script
# This script sets up the entire project environment

set -e  # Exit on error

echo "=================================="
echo "Task Management API - Setup"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
echo "✓ Virtual environment created"
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ Pip upgraded"
echo ""

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    
    # Generate random secret key
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    
    # Update secret key in .env
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/your-secret-key-here-change-in-production-use-strong-random-string/$SECRET_KEY/" .env
    else
        # Linux
        sed -i "s/your-secret-key-here-change-in-production-use-strong-random-string/$SECRET_KEY/" .env
    fi
    
    echo "✓ .env file created with random SECRET_KEY"
else
    echo "✓ .env file already exists"
fi
echo ""

# Initialize database
echo "🗄️  Initializing database..."
python3 -m src.utils.database
echo "✓ Database initialized"
echo ""

echo "=================================="
echo "✅ Setup Complete!"
echo "=================================="
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the server: uvicorn src.main:app --reload"
echo "  3. Open browser: http://localhost:8000/docs"
echo ""
echo "To run tests:"
echo "  pytest tests/"
echo ""
echo "For more information, see README.md and DEVELOPMENT.md"
echo ""
