@echo off
echo ================================================
echo    GHOST IMPERIUM v1.0 Professional
echo    Launching System...
echo ================================================
echo.

:: Активация виртуального окружения
call venv\Scripts\activate.bat

:: Запуск системы
python start.py

:: Если упало
if errorlevel 1 (
    echo.
    echo ================================================
    echo    ERROR: Система завершилась с ошибкой
    echo ================================================
    echo.
    echo Проверьте логи в data/logs/
    echo.
    pause
)
