@echo off
REM Setup script for Student Doubt Clarification System (Windows)
REM This script will set up the project and run both backend and frontend

echo.
echo ====================================
echo SYNYCS - Setup Script
echo Student Doubt Clarification System
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Python found: 
python --version
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
)
echo.

REM Activate virtual environment
echo [3/5] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo.

REM Install requirements
echo [4/5] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully!
echo.

REM Success message
echo [5/5] Setup completed successfully!
echo.
echo ====================================
echo READY TO START
echo ====================================
echo.
echo To start the system:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   python main.py
echo.
echo Terminal 2 (Frontend):
echo   streamlit run app.py
echo.
echo Then open your browser to:
echo   http://localhost:8501
echo.
echo Backend API docs: http://localhost:8000/docs
echo.

pause
