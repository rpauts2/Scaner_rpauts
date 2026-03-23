"""
Автоматическое тестирование баланса
Запускает проверку на твоем аккаунте
"""
import asyncio
import sys
from datetime import datetime
from loguru import logger

# Настройка логгера
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | <level>{message}</level>", level="INFO")
logger.add("data/logs/test_{time:YYYY-MM-DD}.log", rotation="00:00", retention="7 days", level="DEBUG")

from backend.auto_balance_checker import AutoBalanceChecker


async def run_test():
    """Запуск тестов"""
    print("\n" + "="*70)
    print(" АВТОМАТИЧЕСКОЕ ТЕСТИРОВАНИЕ ПРОВЕРКИ БАЛАНСА")
    print("="*70)
    print(f"🕐 Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")
    
    # Тестовый аккаунт
    test_account = {
        "account_id": "1 тест",
        "bookmaker": "marathon",
        "login": "",  # ← НУЖНО ВПИСАТЬ
        "password": ""  # ← НУЖНО ВПИСАТЬ
    }
    
    # Проверка что данные введены
    if not test_account["login"] or not test_account["password"]:
        print("\n⚠️  НУЖНО ВПИСАТЬ ДАННЫЕ АККАУНТА!")
        print("\n📝 Открой test_balance_full.py и впиши:")
        print('    "login": "ТВОЙ_ЛОГИН",')
        print('    "password": "ТВОЙ_ПАРОЛЬ"')
        print("\n💡 Или создай .env файл с данными")
        return False
    
    checker = AutoBalanceChecker()
    
    try:
        # Этап 1: Инициализация
        print("\n📡 ЭТАП 1: Инициализация...")
        await checker.initialize()
        print("✅ Браузер запущен\n")
        
        # Этап 2: Проверка баланса
        print("📡 ЭТАП 2: Проверка баланса...")
        print(f"   БК: {test_account['bookmaker']}")
        print(f"   Аккаунт: {test_account['account_id']}")
        print(f"   Логин: {test_account['login']}")
        print()
        
        balance = await checker.check_and_save_balance(
            account_id=test_account["account_id"],
            bookmaker=test_account["bookmaker"],
            login=test_account["login"],
            password=test_account["password"]
        )
        
        # Этап 3: Результат
        print("\n📊 ЭТАП 3: Результат")
        print("="*70)
        
        if balance:
            print(f"✅ БАЛАНС НАЙДЕН: {balance:,.2f}₽")
            print("✅ Сессия сохранена в data/sessions/")
            print("✅ Скриншоты в data/debug/")
            print("\n🎉 ТЕСТ ПРОЙДЕН УСПЕШНО!")
            return True
        else:
            print("❌ БАЛАНС НЕ НАЙДЕН!")
            print("⚠️  Проверь скриншоты в data/debug/")
            print("⚠️  Проверь логи в data/logs/")
            print("\n⚠️  ТЕСТ ПРОВАЛЕН!")
            return False
            
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\n📝 Детали:")
        import traceback
        traceback.print_exc()
        print("\n⚠️  ТЕСТ ПРОВАЛЕН!")
        return False
        
    finally:
        # Закрытие
        print("\n📡 Закрытие...")
        await checker.close()
        print("✅ Готово!\n")
        print("="*70 + "\n")


if __name__ == "__main__":
    result = asyncio.run(run_test())
    sys.exit(0 if result else 1)
