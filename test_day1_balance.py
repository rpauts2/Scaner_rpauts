"""
Day 1: Balance Integration Test
Тестирование интеграции баланса
"""
import asyncio
from backend.bookmaker_balance import BookmakerBalanceChecker


async def test_balance_checker():
    """Тест проверки баланса"""
    print("="*60)
    print("🧪 ТЕСТИРОВАНИЕ BOOKMAKER BALANCE CHECKER")
    print("="*60)
    
    checker = BookmakerBalanceChecker()
    
    try:
        # Инициализация
        print("\n📡 Инициализация Playwright...")
        await checker.initialize()
        print("✅ Playwright инициализирован")
        
        # Тест на одном аккаунте (ЗАПОЛНИ СВОИ ДАННЫЕ!)
        print("\n📡 Тестирование на аккаунте...")
        
        # ЗАПОЛНИ СВОИ РЕАЛЬНЫЕ ДАННЫЕ:
        test_account = {
            "bookmaker": "marathon",  # marathon, fonbet, pinnacle, olimp, 1xbet
            "login": "YOUR_LOGIN",     # Твой логин
            "password": "YOUR_PASSWORD"  # Твой пароль
        }
        
        if test_account["login"] == "YOUR_LOGIN":
            print("⚠️ ВВЕДИ СВОИ РЕАЛЬНЫЕ ДАННЫЕ В test_account!")
            print("\nПример:")
            print('test_account = {')
            print('    "bookmaker": "marathon",')
            print('    "login": "my_login",')
            print('    "password": "my_password"')
            print('}')
            return
        
        balance = await checker.check_balance(
            bookmaker=test_account["bookmaker"],
            login=test_account["login"],
            password=test_account["password"]
        )
        
        if balance:
            print(f"\n✅ БАЛАНС: {balance:,.2f}₽")
        else:
            print("\n❌ Баланс не найден!")
            
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        
    finally:
        # Закрытие
        print("\n📡 Закрытие...")
        await checker.close()
        print("✅ Закрыто")
    
    print("\n" + "="*60)
    print("📊 РЕЗУЛЬТАТЫ ТЕСТА")
    print("="*60)
    print("✅ Playwright работает")
    print("✅ Селекторы найдены" if balance else "⚠️ Селекторы не найдены")
    print("✅ Баланс найден" if balance else "⚠️ Баланс не найден")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(test_balance_checker())
