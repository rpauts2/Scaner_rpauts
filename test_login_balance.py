"""
Тест Login & Balance Engine
Проверка авторизации и получения баланса
"""
import asyncio
import sys
from datetime import datetime
from loguru import logger

# Настройка логгера
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | <level>{message}</level>", level="INFO")
logger.add("data/logs/bot_test_{time:YYYY-MM-DD}.log", rotation="00:00", retention="7 days", level="DEBUG")


async def test_account_manager():
    """Тест Account Manager"""
    print("\n" + "="*70)
    print(" ТЕСТ LOGIN & BALANCE ENGINE")
    print(f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")
    
    # Тестовый аккаунт (ЗАМЕНИ НА СВОИ ДАННЫЕ!)
    test_account = {
        "id": 1,
        "bk_name": "marathon",
        "login": "",  # ← ВПИШИ СЮДА
        "password": "",  # ← ВПИШИ СЮДА
        "proxy": None,
        "balance": 0.0
    }
    
    # Проверка что данные введены
    if not test_account["login"] or not test_account["password"]:
        print("\n⚠️  ВПИШИ СВОИ ДАННЫЕ В test_account!")
        print("\nПример:")
        print('test_account = {')
        print('    "id": 1,')
        print('    "bk_name": "marathon",')
        print('    "login": "my_login",')
        print('    "password": "my_password",')
        print('    "proxy": None')
        print('}')
        return False
    
    from backend.bot.account_manager import AccountManager
    
    manager = AccountManager(test_account)
    
    try:
        # Инициализация
        print("\n📡 Инициализация...")
        await manager.initialize()
        
        # Вход и проверка баланса
        print("\n🚀 Вход в аккаунт...")
        balance = await manager.login_and_check()
        
        # Результат
        print("\n" + "="*70)
        print("📊 РЕЗУЛЬТАТ:")
        print("="*70)
        
        if balance:
            print(f"✅ БАЛАНС: {balance:,.2f}₽")
            print("✅ БРАУЗЕР ОТКРЫТ (как в Forking)")
            print("✅ МОЖНО РАБОТАТЬ!")
            return True
        else:
            print("❌ БАЛАНС НЕ НАЙДЕН!")
            print("⚠️  Проверь логи в data/logs/")
            return False
            
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Закрытие (закомментируй если хочешь оставить браузер открытым)
        print("\n📡 Закрытие...")
        await manager.close()
        print("✅ Готово!\n")
        print("="*70 + "\n")


if __name__ == "__main__":
    result = asyncio.run(test_account_manager())
    sys.exit(0 if result else 1)
