"""
Тест драйверов
Проверка что архитектура работает
"""
import asyncio
from backend.auto_balance_checker_v2 import AutoBalanceCheckerV2
from loguru import logger
import sys

logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>", level="DEBUG")


async def test_drivers():
    """Тест драйверов"""
    print("\n" + "="*70)
    print(" ТЕСТ АРХИТЕКТУРЫ ДРАЙВЕРОВ")
    print("="*70 + "\n")
    
    # Импортируем драйверы
    from backend.drivers import DRIVER_REGISTRY
    
    print(f"📦 Зарегистрировано драйверов: {len(DRIVER_REGISTRY)}")
    for name in DRIVER_REGISTRY.keys():
        print(f"   ✅ {name}")
    print()
    
    # Тестовый аккаунт
    test_account = {
        "account_id": "1 тест",
        "bookmaker": "marathon",
        "login": "",  # ← ВПИШИ
        "password": ""  # ← ВПИШИ
    }
    
    if not test_account["login"] or not test_account["password"]:
        print("⚠️  ВПИШИ ДАННЫЕ!")
        print("\nПример:")
        print('test_account = {')
        print('    "bookmaker": "marathon",')
        print('    "login": "my_login",')
        print('    "password": "my_password"')
        print('}')
        return False
    
    checker = AutoBalanceCheckerV2()
    
    try:
        # Инициализация
        print("📡 Инициализация...")
        await checker.initialize()
        
        # Проверка
        print("\n🚀 Проверка баланса...")
        balance = await checker.check_balance(
            account_id=test_account["account_id"],
            bookmaker=test_account["bookmaker"],
            login=test_account["login"],
            password=test_account["password"]
        )
        
        # Результат
        print("\n" + "="*70)
        print(" РЕЗУЛЬТАТ:")
        print("="*70)
        
        if balance:
            print(f"✅ БАЛАНС: {balance:,.2f}₽")
            print("✅ ДРАЙВЕР РАБОТАЕТ!")
            return True
        else:
            print("❌ БАЛАНС НЕ НАЙДЕН!")
            return False
            
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        print("\n📡 Закрытие...")
        await checker.close()
        print("✅ Готово!\n")


if __name__ == "__main__":
    result = asyncio.run(test_drivers())
    
    if result:
        print("="*70)
        print(" 🎉 АРХИТЕКТУРА ДРАЙВЕРОВ РАБОТАЕТ!")
        print("="*70)
        print("\nТеперь добавь другие БК:")
        print("1. Скопируй backend/drivers/marathon_driver.py")
        print("2. Переименуй в fonbet_driver.py")
        print("3. Измени селекторы")
        print("4. Готово!")
        print("="*70 + "\n")
