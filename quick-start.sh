#!/bin/bash

# AI Interview Platform - Quick Start Script (Linux/Mac)
# This script sets up the entire development environment

set -e

echo "🤖 AI Interview Platform - Quick Start"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "${BLUE}Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi
echo "✅ Python 3 found"

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
echo "✅ Node.js found"

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker."
    exit 1
fi
echo "✅ Docker found"

echo ""

# Start infrastructure
echo -e "${BLUE}Starting infrastructure services (PostgreSQL, Qdrant, Redis)...${NC}"
cd backend
docker-compose up -d
echo "✅ Infrastructure services started"
echo ""

# Wait for services to be ready
echo -e "${YELLOW}Waiting for services to be ready...${NC}"
sleep 10

# Backend setup
echo -e "${BLUE}Setting up backend...${NC}"

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Backend dependencies installed"

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating from example...${NC}"
    cp .env.example .env
    echo "⚠️  Please edit backend/.env with your API keys before running the server"
fi

# Initialize database
echo -e "${BLUE}Initializing database...${NC}"
python scripts/init_db.py
echo "✅ Database initialized"

# Load Qdrant data
echo -e "${BLUE}Loading Qdrant vector data...${NC}"
python scripts/load_qdrant_data.py
echo "✅ Vector data loaded"

cd ..

# Frontend setup
echo -e "${BLUE}Setting up frontend...${NC}"
cd frontend

# Install dependencies
npm install --silent
echo "✅ Frontend dependencies installed"

# Check for .env file
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  No .env file found. Creating from example...${NC}"
    cp .env.example .env
fi

cd ..

# Summary
echo ""
echo -e "${GREEN}======================================"
echo "✅ Setup Complete!"
echo "======================================${NC}"
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Configure Backend:"
echo "   Edit backend/.env with your API keys"
echo ""
echo "2. Start Backend:"
echo "   cd backend"
echo "   source venv/bin/activate"
echo "   uvicorn app.main:app --reload"
echo ""
echo "3. Start Frontend (in a new terminal):"
echo "   cd frontend"
echo "   npm run dev"
echo ""
echo "4. Access the application:"
echo "   Frontend: http://localhost:5173"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "📚 For more information, see README.md"
echo ""
