"""
Тест проверки баланса на реальном аккаунте
"""
import asyncio
import sys
from backend.auto_balance_checker import AutoBalanceChecker


async def test_balance():
    """Тест на реальном аккаунте"""
    print("="*60)
    print("🧪 ТЕСТ ПРОВЕРКИ БАЛАНСА")
    print("="*60)
    
    # ТВОЙ АККАУНТ (замени на свои данные!)
    test_account = {
        "account_id": "1 тест",
        "bookmaker": "marathon",
        "login": "",  # ← ВПИШИ СЮДА СВОЙ ЛОГИН
        "password": ""  # ← ВПИШИ СЮДА СВОЙ ПАРОЛЬ
    }
    
    # Проверка что данные введены
    if not test_account["login"] or not test_account["password"]:
        print("\n⚠️  ВПИШИ СВОИ ДАННЫЕ В test_account!")
        print("\nПример:")
        print('test_account = {')
        print('    "account_id": "1 тест",')
        print('    "bookmaker": "marathon",')
        print('    "login": "my_login",')
        print('    "password": "my_password"')
        print('}')
        return
    
    checker = AutoBalanceChecker()
    
    try:
        # Инициализация
        print("\n📡 Инициализация...")
        await checker.initialize()
        
        # Проверка баланса
        print(f"\n📡 Проверка баланса {test_account['bookmaker']}...")
        balance = await checker.check_and_save_balance(
            account_id=test_account["account_id"],
            bookmaker=test_account["bookmaker"],
            login=test_account["login"],
            password=test_account["password"]
        )
        
        # Результат
        print("\n" + "="*60)
        print("📊 РЕЗУЛЬТАТ:")
        print("="*60)
        
        if balance:
            print(f"✅ БАЛАНС: {balance:,.2f}₽")
            print("✅ Сессия сохранена!")
            print("✅ Следующая проверка будет быстрее!")
        else:
            print("❌ Баланс не найден!")
            print("⚠️  Проверь скриншоты в data/debug/")
        
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Закрытие
        print("\n📡 Закрытие...")
        await checker.close()
        print("\n✅ Готово!")


if __name__ == "__main__":
    asyncio.run(test_balance())
