@echo off
REM =====================================================
REM GHOST IMPERIUM v1.0 - Production Setup Script
REM =====================================================

echo.
echo ============================================================
echo 👻 GHOST IMPERIUM v1.0 - PRODUCTION SETUP
echo ============================================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found! Please install Python 3.11+
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Create virtual environment
echo 📦 Creating virtual environment...
python -m venv ghost_env
if errorlevel 1 (
    echo ❌ Failed to create virtual environment
    pause
    exit /b 1
)

echo ✅ Virtual environment created
echo.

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

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip
echo.

REM Install dependencies
echo 📥 Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Failed to install dependencies
    echo Trying with --no-cache-dir...
    pip install --no-cache-dir -r requirements.txt
)

echo ✅ Dependencies installed
echo.

REM Install Playwright browsers
echo 🌐 Installing Playwright browsers...
playwright install chromium
if errorlevel 1 (
    echo ⚠️ Playwright browser installation had issues
    echo You can install manually later with: playwright install chromium
)

echo ✅ Playwright browsers installed
echo.

REM Create necessary directories
echo 📁 Creating project directories...
if not exist "data" mkdir data
if not exist "data\logs" mkdir data\logs
if not exist "data\sessions" mkdir data\sessions
if not exist "data\debug" mkdir data\debug
if not exist "backend" mkdir backend
if not exist "backend\bonus" mkdir backend\bonus

echo ✅ Directories created
echo.

REM Create .env file if not exists
if not exist ".env" (
    echo 📝 Creating .env file...
    echo # GHOST IMPERIUM Configuration > .env
    echo FLASK_ENV=production >> .env
    echo API_HOST=0.0.0.0 >> .env
    echo API_PORT=5000 >> .env
    echo LOG_LEVEL=INFO >> .env
    echo ✅ .env file created
    echo.
)

REM Test the system
echo 🧪 Testing system components...
echo.

echo Testing Python imports...
python -c "import flask; import flask_cors; import flask_socketio; import customtkinter; import playwright; print('✅ All core imports successful')" 2>nul
if errorlevel 1 (
    echo ⚠️ Some imports failed - check installation
)

echo.
echo Testing bonus system...
python -c "from backend.bonus.optimized_bonus_system import bonus_db, bonus_optimizer, session_manager; print('✅ Bonus system loaded successfully')" 2>nul
if errorlevel 1 (
    echo ⚠️ Bonus system test failed - check backend/bonus/ directory
)

echo.
echo Testing account manager...
python -c "from account_manager import AccountDatabase, AuthManager; print('✅ Account manager loaded successfully')" 2>nul
if errorlevel 1 (
    echo ⚠️ Account manager test failed
)

echo.
echo ============================================================
echo ✅ SETUP COMPLETE!
echo ============================================================
echo.
echo 📋 NEXT STEPS:
echo.
echo 1. Start the API server:
echo    python backend/api_server.py
echo.
echo 2. In another terminal, start the UI:
echo    python premium_ui.py
echo.
echo 3. Or use the quick start script:
echo    RUN_SYSTEM.bat
echo.
echo 4. To build EXE:
echo    python build_exe.py
echo.
echo ============================================================
echo 📚 DOCUMENTATION:
echo.
echo - API Server: http://localhost:5000/api
echo - Bonus API: http://localhost:5000/api/bonus
echo - Logs: data/logs/
echo.
echo ============================================================
echo.
pause