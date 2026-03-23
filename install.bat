@echo off
echo ================================================
echo    GHOST IMPERIUM v1.0 Professional
echo    Installation Script for Windows
echo ================================================
echo.

:: Проверка Python
echo [1/5] Проверка Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python не найден!
    echo Установите Python 3.10+ с https://www.python.org/downloads/
    pause
    exit /b 1
)
echo OK: Python установлен

:: Создание виртуального окружения
echo.
echo [2/5] Создание виртуального окружения...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Не удалось создать виртуальное окружение
    pause
    exit /b 1
)
echo OK: Виртуальное окружение создано

:: Активация виртуального окружения
echo.
echo [3/5] Активация виртуального окружения...
call venv\Scripts\activate.bat

:: Установка зависимостей
echo.
echo [4/5] Установка зависимостей...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Не удалось установить зависимости
    pause
    exit /b 1
)
echo OK: Зависимости установлены

:: Установка Playwright браузеров
echo.
echo [5/5] Установка браузеров Playwright...
playwright install chromium
playwright install-deps chromium
echo OK: Браузеры установлены

:: Создание директорий
echo.
echo Создание директорий...
mkdir config\profiles 2>nul
mkdir data\logs 2>nul
mkdir data\sessions 2>nul
mkdir backend\bonus 2>nul
mkdir logs 2>nul
echo OK: Директории созданы

:: Финальное сообщение
echo.
echo ================================================
echo    УСТАНОВКА ЗАВЕРШЕНА!
echo ================================================
echo.
echo Следующие шаги:
echo 1. Запустите: start.bat
echo 2. Пройдите мастер настройки
echo 3. Начните зарабатывать!
echo.
echo Для справки откройте: README_PROFESSIONAL.md
echo.
pause
