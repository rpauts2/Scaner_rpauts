@echo off
chcp 65001 >nul
echo ==================================================
echo    GHOST IMPERIUM v1.0 - EXE Builder
echo ==================================================
echo.
echo Создание standalone EXE файла
echo.

cd /d "%~dp0"

:: Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python не найден!
    echo Установите Python 3.10+ с https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Запуск сборщика
echo Запуск сборщика...
echo.

python build_exe.py

echo.
echo ==================================================
pause
