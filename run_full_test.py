"""
Полное автоматическое тестирование системы
Запускает все тесты и проверяет работоспособность
"""
import asyncio
import sys
import os
from datetime import datetime
from loguru import logger

# Настройка логгера
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | <level>{message}</level>", level="INFO")
logger.add("data/logs/full_test_{time:YYYY-MM-DD}.log", rotation="00:00", retention="7 days", level="DEBUG")


async def test_demo_mode():
    """Тест демо режима"""
    print("\n" + "="*70)
    print(" ТЕСТ 1: ДЕМО РЕЖИМ (без реальных данных)")
    print("="*70 + "\n")
    
    from backend.demo_balance_checker import DemoBalanceChecker
    
    checker = DemoBalanceChecker()
    
    # Тестовые аккаунты
    test_accounts = [
        {"account_id": "demo_1", "bookmaker": "marathon"},
        {"account_id": "demo_2", "bookmaker": "fonbet"},
        {"account_id": "demo_3", "bookmaker": "pinnacle"}
    ]
    
    total_balance = 0
    
    for account in test_accounts:
        logger.info(f"Проверка {account['bookmaker']} ({account['account_id']})...")
        balance = await checker.check_balance_demo(
            account_id=account["account_id"],
            bookmaker=account["bookmaker"]
        )
        total_balance += balance
    
    print(f"\n✅ ДЕМО ТЕСТ ПРОЙДЕН")
    print(f"💰 Общий баланс: {total_balance:,.2f}₽")
    print("="*70 + "\n")
    
    return True


async def test_auto_checker_structure():
    """Тест структуры AutoBalanceChecker"""
    print("\n" + "="*70)
    print(" ТЕСТ 2: ПРОВЕРКА СТРУКТУРЫ AutoBalanceChecker")
    print("="*70 + "\n")
    
    from backend.auto_balance_checker import AutoBalanceChecker
    
    checker = AutoBalanceChecker()
    
    # Проверка что все методы есть
    methods = [
        'initialize',
        'close',
        'check_and_save_balance',
        '_auto_find_field',
        '_auto_find_balance',
        '_save_session'
    ]
    
    for method in methods:
        if hasattr(checker, method):
            logger.info(f"✅ Метод {method} найден")
        else:
            logger.error(f"❌ Метод {method} НЕ найден")
            return False
    
    print("\n✅ СТРУКТУРА ПРОВЕРЕНА")
    print("="*70 + "\n")
    
    return True


async def test_desktop_app_imports():
    """Тест импортов Desktop App"""
    print("\n" + "="*70)
    print(" ТЕСТ 3: ПРОВЕРКА ИМПОРТОВ Desktop App")
    print("="*70 + "\n")
    
    try:
        # Проверка импортов
        logger.info("Проверка импорта PyQt6...")
        from PyQt6.QtWidgets import QApplication
        logger.info("✅ PyQt6 импортирован")
        
        logger.info("Проверка импорта AutoBalanceChecker...")
        from backend.auto_balance_checker import AutoBalanceChecker
        logger.info("✅ AutoBalanceChecker импортирован")
        
        logger.info("Проверка импорта DemoBalanceChecker...")
        from backend.demo_balance_checker import DemoBalanceChecker
        logger.info("✅ DemoBalanceChecker импортирован")
        
        print("\n✅ ВСЕ ИМПОРТЫ РАБОТАЮТ")
        print("="*70 + "\n")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Ошибка импорта: {e}")
        return False


async def test_file_structure():
    """Тест структуры файлов"""
    print("\n" + "="*70)
    print(" ТЕСТ 4: ПРОВЕРКА СТРУКТУРЫ ФАЙЛОВ")
    print("="*70 + "\n")
    
    required_files = [
        "backend/auto_balance_checker.py",
        "backend/demo_balance_checker.py",
        "backend/session_balance_checker.py",
        "desktop_app.py",
        "test_balance_full.py",
        "AUTO_TEST_INSTRUCTION.md"
    ]
    
    all_exist = True
    
    for filepath in required_files:
        if os.path.exists(filepath):
            logger.info(f"✅ Файл найден: {filepath}")
        else:
            logger.error(f"❌ Файл НЕ найден: {filepath}")
            all_exist = False
    
    if all_exist:
        print("\n✅ ВСЕ ФАЙЛЫ НА МЕСТЕ")
        print("="*70 + "\n")
    else:
        print("\n❌ НЕКОТОРЫЕ ФАЙЛЫ ОТСУТСТВУЮТ")
        print("="*70 + "\n")
    
    return all_exist


async def run_full_test():
    """Запуск полного тестирования"""
    print("\n" + "="*70)
    print(" АВТОМАТИЧЕСКОЕ ТЕСТИРОВАНИЕ GHOST IMPERIUM")
    print(f" 🕐 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")
    
    tests = [
        ("Структура файлов", test_file_structure),
        ("Импорты Desktop App", test_desktop_app_imports),
        ("Структура AutoBalanceChecker", test_auto_checker_structure),
        ("Демо режим", test_demo_mode)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"❌ Тест '{test_name}' провален: {e}")
            results.append((test_name, False))
    
    # Итоговый отчет
    print("\n" + "="*70)
    print(" ИТОГОВЫЙ ОТЧЕТ")
    print("="*70 + "\n")
    
    for test_name, result in results:
        status = "✅ ПРОЙДЕН" if result else "❌ ПРОВАЛЕН"
        print(f"{status}: {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n📊 Пройдено: {passed}/{total} тестов")
    
    if passed == total:
        print("\n🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ! СИСТЕМА ГОТОВА!")
        print("="*70 + "\n")
        return True
    else:
        print(f"\n⚠️  {total - passed} тест(а) провалено")
        print("="*70 + "\n")
        return False


if __name__ == "__main__":
    result = asyncio.run(run_full_test())
    
    # Сохранение результата
    with open("data/test_result.json", 'w', encoding='utf-8') as f:
        import json
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "passed": result,
            "tests_count": 4
        }, f, ensure_ascii=False, indent=2)
    
    sys.exit(0 if result else 1)
