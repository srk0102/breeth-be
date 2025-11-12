@echo off
REM Breeth AI Backend Setup Script for Windows
REM This script automates the setup process

echo.
echo ========================================
echo Breeth AI Backend Setup
echo ========================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from python.org
    pause
    exit /b 1
)
echo Python found!
echo.

REM Create virtual environment
echo Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping...
) else (
    python -m venv venv
    echo Virtual environment created!
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt
echo Dependencies installed!
echo.

REM Setup .env file
echo Setting up environment configuration...
if exist .env (
    echo .env file already exists. Skipping...
) else (
    copy .env.example .env
    echo Created .env file from template
    echo.
    echo IMPORTANT: Edit .env and add your OpenAI API key!
    echo Get your key from: https://platform.openai.com/api-keys
    echo.
)

REM Display next steps
echo.
echo ========================================
echo Setup complete!
echo ========================================
echo.
echo Next steps:
echo   1. Edit .env and add your OPENAI_API_KEY
echo   2. Activate the virtual environment:
echo      venv\Scripts\activate
echo   3. Run the server:
echo      python server.py
echo.
echo After starting, the server will be available at:
echo   http://127.0.0.1:8000
echo   API Docs: http://127.0.0.1:8000/docs
echo.
pause

