@echo off
echo ========================================
echo AI Research Tracker - Setup Script
echo ========================================
echo.

echo [1/5] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)
echo.

echo [2/5] Creating virtual environment...
cd backend
python -m venv venv
echo.

echo [3/5] Activating virtual environment...
call venv\Scripts\activate
echo.

echo [4/5] Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt
echo.

echo [5/5] Setting up environment file...
if not exist .env (
    copy .env.example .env
    echo Created .env file - please edit with your settings
) else (
    echo .env file already exists
)
echo.

echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Edit backend\.env with your database settings
echo 2. Start PostgreSQL: docker-compose up -d postgres
echo 3. Initialize database: python scripts\init_db.py
echo 4. Start backend: python backend\main.py
echo.
echo Backend will run at: http://localhost:8000
echo.

pause
