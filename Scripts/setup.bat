@echo off
echo ====================================
echo VTU Results Fetcher - Setup Script
echo ====================================
echo.

echo Installing Python dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo Error: Failed to install Python dependencies
    pause
    exit /b 1
)

echo.
echo Installing Frontend dependencies...
cd ..\frontend
call npm install

if %errorlevel% neq 0 (
    echo Error: Failed to install frontend dependencies
    pause
    exit /b 1
)

cd ..

echo.
echo ====================================
echo Setup completed successfully!
echo ====================================
echo.
echo To run the application:
echo 1. Start backend:  python api.py
echo 2. Start frontend: cd frontend ^&^& npm run dev
echo.
echo Press any key to exit...
pause >nul
