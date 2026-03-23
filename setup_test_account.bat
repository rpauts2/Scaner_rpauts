@echo off
chcp 65001 >nul
echo ================================================================
echo    БЫСТРАЯ НАСТРОЙКА ТЕСТОВОГО АККАУНТА
echo ================================================================
echo.
echo Введи данные своего аккаунта Marathonbet:
echo.

set /p LOGIN="Логин: "
set /p PASSWORD="Пароль: "

echo.
echo Сохранение данных...

(
echo TEST_ACCOUNT = {
echo     "account_id": "1 тест",
echo     "bookmaker": "marathon",
echo     "login": "%LOGIN%",
echo     "password": "%PASSWORD%"
echo }
) > test_account.py

echo ✅ Данные сохранены в test_account.py
echo.
echo ================================================================
echo    ТЕПЕРЬ МОЖНО ЗАПУСТИТЬ ТЕСТ:
echo ================================================================
echo.
echo    python test_balance_full.py
echo.
echo ================================================================
pause
