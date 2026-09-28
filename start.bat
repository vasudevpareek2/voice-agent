@echo off
echo ========================================
echo Thrillophilia AI Voice Agent - Startup
echo ========================================
echo.

echo Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9 or higher
    pause
    exit /b 1
)

echo.
echo Checking virtual environment...
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

echo.
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo Checking environment file...
if not exist ".env" (
    echo Creating .env file from .env.example...
    copy ..\.env.example .env
    echo Please edit .env file with your configuration if needed
    echo.
)

echo.
echo ========================================
echo Starting Thrillophilia AI Voice Agent
echo ========================================
echo.
echo The server will start at: http://localhost:8000
echo Open your browser and navigate to: http://localhost:8000/static/index.html
echo.
echo Press Ctrl+C to stop the server
echo.

python main.py

pause
