#!/bin/bash

# Azure AI Foundry Chatbot Setup Script
# This script helps set up the development environment

set -e

echo "🚀 Setting up Azure AI Foundry Chatbot..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Docker is installed (optional)
if command -v docker &> /dev/null; then
    echo "✅ Docker is available"
else
    echo "⚠️  Docker is not installed (optional for containerized deployment)"
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing Python dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs
mkdir -p data

# Copy environment template
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your Azure credentials"
else
    echo "✅ .env file already exists"
fi

# Run initial tests
echo "🧪 Running initial tests..."
python -m pytest tests/ -v --tb=short

# Check if Azure CLI is installed
if command -v az &> /dev/null; then
    echo "✅ Azure CLI is available"
    echo "💡 Run 'az login' to authenticate with Azure"
else
    echo "⚠️  Azure CLI is not installed"
    echo "💡 Install it from: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit .env file with your Azure credentials"
echo "2. Run 'az login' to authenticate with Azure"
echo "3. Start the API server: uvicorn src.api.main:app --reload"
echo "4. Visit http://localhost:8000/docs for API documentation"
echo ""
echo "For more information, see docs/deployment.md"
