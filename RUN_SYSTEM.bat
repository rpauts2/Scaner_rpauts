@echo off
chcp 65001 >nul
echo ==================================================
echo    GHOST IMPERIUM v1.0 - Full System Launcher
echo ==================================================
echo.
echo Запуск системы...
echo.

cd /d "%~dp0"

:: Запуск полной системы
python run_full_system.py

echo.
echo ==================================================
pause
