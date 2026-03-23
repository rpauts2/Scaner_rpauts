@echo off
title 👻 GHOST IMPERIUM PRO - Premium UI
color 0A

echo.
echo  ╔════════════════════════════════════════════════════════════╗
echo  ║                                                            ║
echo  ║     👻 GHOST IMPERIUM PRO - Premium Fork Scanner UI 👻     ║
echo  ║                                                            ║
echo  ║     Account Management + Authorization System              ║
echo  ║                                                            ║
echo  ╚════════════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Install Python 3.8+
    pause
    exit /b 1
)

echo [*] Checking dependencies...

REM Install dependencies if needed
pip show customtkinter >nul 2>&1
if errorlevel 1 (
    echo [+] Installing customtkinter...
    pip install customtkinter -q
)

pip show cryptography >nul 2>&1
if errorlevel 1 (
    echo [+] Installing cryptography...
    pip install cryptography -q
)

pip show playwright >nul 2>&1
if errorlevel 1 (
    echo [+] Installing playwright...
    pip install playwright -q
    echo [+] Installing browsers...
    python -m playwright install chromium
)

echo.
echo [*] Starting Ghost Imperium PRO...
echo.
python premium_ui.py

if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start. Check console for details.
    pause
)
