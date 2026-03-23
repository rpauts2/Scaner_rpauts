@echo off
echo ==================================================
echo    GHOST IMPERIUM v1.0 - API Server
echo ==================================================
echo.
echo Запуск API Server...
echo.

cd /d "%~dp0"

python backend\api_server.py

pause
