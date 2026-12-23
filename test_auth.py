"""
Тест авторизации в Marathonbet
Запуск: python test_auth.py
"""

import asyncio
import sys

async def test_marathon_auth():
    """Тест авторизации в Marathon"""
    from account_manager import Account, MarathonAuthEngine
    
    print("=" * 50)
    print("🧪 ТЕСТ АВТОРИЗАЦИИ В MARATHONBET")
    print("=" * 50)
    
    # Создаём тестовый аккаунт (замените на реальные данные)
    test_account = Account(
        id="test_marathon",
        bookmaker="marathon",
        login="",  # ВАШ ЛОГИН ИЛИ ТЕЛЕФОН
        password=""  # ВАШ ПАРОЛЬ
    )
    
    if not test_account.login or not test_account.password:
        print("❌ Укажите логин и пароль в test_auth.py")
        return
    
    # Запускаем авторизацию
    engine = MarathonAuthEngine()
    
    print(f"\n📝 Логин: {test_account.login}")
    print(f"🔐 Пароль: {'*' * len(test_account.password)}")
    print("\n⏳ Авторизация...\n")
    
    result = await engine.login(test_account)
    
    if result.success:
        print("=" * 50)
        print("✅ УСПЕХ!")
        print(f"💰 Баланс: {result.balance}")
        print(f"📝 Сообщение: {result.message}")
        print("=" * 50)
    else:
        print("=" * 50)
        print("❌ ОШИБКА!")
        print(f"📝 {result.message}")
        print("=" * 50)
        
        # Предлагаем посмотреть скриншоты
        print("\n📸 Скриншоты сохранены в:")
        print("  - debug_marathon_1_homepage.png")
        print("  - debug_marathon_2_modal.png")
        print("  - debug_marathon_3_filled.png")
        print("  - debug_marathon_4_result.png")


class TestAuth:
    """Тест авторизации в Marathonbet"""
    
    def __init__(self):
        pass
    
    def run(self):
        """Запуск теста авторизации"""
        asyncio.run(self._test_marathon_auth())
    
    async def _test_marathon_auth(self):
        """Тест авторизации в Marathon"""
        from account_manager import Account, MarathonAuthEngine
        
        print("=" * 50)
        print("🧪 ТЕСТ АВТОРИЗАЦИИ В MARATHONBET")
        print("=" * 50)
        
        # Создаём тестовый аккаунт (замените на реальные данные)
        test_account = Account(
            id="test_marathon",
            bookmaker="marathon",
            login="",  # ВАШ ЛОГИН ИЛИ ТЕЛЕФОН
            password=""  # ВАШ ПАРОЛЬ
        )
        
        if not test_account.login or not test_account.password:
            print("❌ Укажите логин и пароль в test_auth.py")
            return
        
        # Запускаем авторизацию
        engine = MarathonAuthEngine()
        
        print(f"\n📝 Логин: {test_account.login}")
        print(f"🔐 Пароль: {'*' * len(test_account.password)}")
        print("\n⏳ Авторизация...\n")
        
        result = await engine.login(test_account)
        
        if result.success:
            print("=" * 50)
            print("✅ УСПЕХ!")
            print(f"💰 Баланс: {result.balance}")
            print(f"📝 Сообщение: {result.message}")
            print("=" * 50)
        else:
            print("=" * 50)
            print("❌ ОШИБКА!")
            print(f"📝 {result.message}")
            print("=" * 50)
            
            # Предлагаем посмотреть скриншоты
            print("\n📸 Скриншоты сохранены в:")
            print("  - debug_marathon_1_homepage.png")
            print("  - debug_marathon_2_modal.png")
            print("  - debug_marathon_3_filled.png")
            print("  - debug_marathon_4_result.png")


if __name__ == "__main__":
    asyncio.run(test_marathon_auth())
