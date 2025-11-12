@echo off
REM Quick start script for Breeth AI Backend (Windows)
REM Activates venv and starts the server

echo.
echo Starting Breeth AI Backend...
echo.

REM Check if venv exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo Run setup.bat first
    pause
    exit /b 1
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if .env exists
if not exist .env (
    echo.
    echo Warning: .env file not found!
    echo The server will run in Simple Agent mode (no AI)
    echo To enable full AI features, create .env with OPENAI_API_KEY
    echo.
)

REM Start server
echo Starting server...
echo.
python server.py

