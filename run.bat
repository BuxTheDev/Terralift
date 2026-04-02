@echo off
echo ============================================
echo  TerraLift - Starting...
echo ============================================

:: Install/update dependencies
echo Installing dependencies...
py -m pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo.
    echo ERROR: Could not install dependencies.
    echo Make sure Python is installed: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo.
echo Starting TerraLift server...
echo.
echo  Open your browser to: http://localhost:8000
echo  Press Ctrl+C to stop.
echo.

py -m uvicorn main:app --reload --port 8000
pause
