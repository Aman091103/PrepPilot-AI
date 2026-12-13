@echo off
REM AI Interview Platform - Quick Start Script (Windows)
REM This script sets up the entire development environment

echo ========================================
echo AI Interview Platform - Quick Start
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Python is not installed. Please install Python 3.10 or higher.
    exit /b 1
)
echo √ Python found

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Node.js is not installed. Please install Node.js 18 or higher.
    exit /b 1
)
echo √ Node.js found

REM Check Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo X Docker is not installed. Please install Docker Desktop.
    exit /b 1
)
echo √ Docker found
echo.

REM Start infrastructure
echo Starting infrastructure services (PostgreSQL, Qdrant, Redis)...
cd backend
docker-compose up -d
if %errorlevel% neq 0 (
    echo X Failed to start infrastructure services
    exit /b 1
)
echo √ Infrastructure services started
echo.

REM Wait for services
echo Waiting for services to be ready...
timeout /t 10 /nobreak >nul
echo.

REM Backend setup
echo Setting up backend...
cd backend

REM Create virtual environment
if not exist "venv" (
    python -m venv venv
    echo √ Virtual environment created
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt
echo √ Backend dependencies installed

REM Check for .env file
if not exist ".env" (
    echo Warning: No .env file found. Creating from example...
    copy .env.example .env
    echo Warning: Please edit backend\.env with your API keys before running the server
)

REM Initialize database
echo Initializing database...
python scripts\init_db.py
if %errorlevel% neq 0 (
    echo X Failed to initialize database
    exit /b 1
)
echo √ Database initialized

REM Load Qdrant data
echo Loading Qdrant vector data...
python scripts\load_qdrant_data.py
if %errorlevel% neq 0 (
    echo X Failed to load vector data
    exit /b 1
)
echo √ Vector data loaded

cd ..

REM Frontend setup
echo Setting up frontend...
cd frontend

REM Install dependencies
call npm install --silent
echo √ Frontend dependencies installed

REM Check for .env file
if not exist ".env" (
    echo Warning: No .env file found. Creating from example...
    copy .env.example .env
)

cd ..

REM Summary
echo.
echo ========================================
echo √ Setup Complete!
echo ========================================
echo.
echo Next Steps:
echo.
echo 1. Configure Backend:
echo    Edit backend\.env with your API keys
echo.
echo 2. Start Backend:
echo    cd backend
echo    venv\Scripts\activate
echo    uvicorn app.main:app --reload
echo.
echo 3. Start Frontend (in a new terminal):
echo    cd frontend
echo    npm run dev
echo.
echo 4. Access the application:
echo    Frontend: http://localhost:5173
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.
echo For more information, see README.md
echo.
pause
