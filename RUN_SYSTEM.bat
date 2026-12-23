@echo off
REM =====================================================
REM GHOST IMPERIUM v1.0 - System Launcher
REM =====================================================

echo.
echo ============================================================
echo 👻 GHOST IMPERIUM v1.0 - SYSTEM LAUNCHER
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "ghost_env\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo Please run setup_production.bat first
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call ghost_env\Scripts\activate.bat
if errorlevel 1 (
    echo ❌ Failed to activate virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment activated
echo.

REM Check if API server is already running
netstat -ano | findstr :5000 >nul 2>&1
if not errorlevel 1 (
    echo ⚠️  API server already running on port 5000
    echo.
    set /p restart="Do you want to restart it? (y/n): "
    if /i "%restart%"=="y" (
        echo.
        echo 🔄 Stopping existing server...
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000') do (
            taskkill /PID %%a /F >nul 2>&1
        )
        timeout /t 2 /nobreak >nul
    ) else (
        echo.
        echo ℹ️  Using existing API server
        goto :start_ui
    )
)

REM Start API server
echo 🚀 Starting API server...
start "GHOST IMPERIUM - API Server" cmd /k "python backend/api_server.py"

REM Wait for server to start
echo ⏳ Waiting for API server to start...
timeout /t 5 /nobreak >nul

REM Check if server started successfully
netstat -ano | findstr :5000 >nul 2>&1
if errorlevel 1 (
    echo ❌ Failed to start API server
    echo Please check for errors in the API server window
    pause
    exit /b 1
)

echo ✅ API server started successfully
echo.

:start_ui
REM Start UI
echo 🖥️  Starting Premium UI...
echo.
echo ============================================================
echo 📋 QUICK REFERENCE:
echo.
echo API Server: http://localhost:5000/api
echo Bonus API:  http://localhost:5000/api/bonus
echo.
echo Press Ctrl+C in UI window to stop
echo Close this window to stop API server
echo ============================================================
echo.

python premium_ui.py

REM Cleanup on exit
echo.
echo 🛑 Shutting down system...

REM Stop API server
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000 2^>nul') do (
    taskkill /PID %%a /F >nul 2>&1
)

echo ✅ System stopped
echo.
pause