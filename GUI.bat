@echo off
echo ================================================
echo    GHOST IMPERIUM v1.0 - GUI Interface
echo ================================================
echo.
echo Запуск графического интерфейса...
echo.

:: Активация виртуального окружения
call venv\Scripts\activate.bat

:: Запуск GUI
python gui_launcher.py

pause
