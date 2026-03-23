"""
Marathonbet Auto Login
Полностью автоматический вход с обходом всех защит
"""
import asyncio
from playwright.async_api import async_playwright, Browser, Page
from loguru import logger
import sys
import os

# Настройка логгера
logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>", level="INFO")


async def test_marathon_login(login: str, password: str):
    """Тест входа в Marathonbet"""
    
    logger.info("🚀 Запуск теста...")
    
    playwright = await async_playwright().start()
    
    browser = await playwright.chromium.launch(
        headless=False,  # Видимый браузер!
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-gpu",
            "--no-sandbox",
            "--window-size=1920,1080"
        ]
    )
    
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    
    page = await context.new_page()
    
    try:
        # Заход на страницу
        logger.info("🌐 Заход на страницу входа...")
        await page.goto("https://www.marathonbet.ru/ru/login.htm", wait_until="domcontentloaded", timeout=30000)
        await asyncio.sleep(3)
        
        # Сохраняем скриншот
        await page.screenshot(path="data/debug/marathon_page.png")
        logger.info("📸 Скриншот: data/debug/marathon_page.png")
        
        # Поиск полей ЧЕРЕЗ JS
        logger.info("🔍 Поиск полей через JavaScript...")
        
        # Вводим логин через JS
        logger.info("⌨️ Ввод логина...")
        await page.evaluate(f'''
            () => {{
                const inputs = document.querySelectorAll('input');
                for (let input of inputs) {{
                    if (input.type === 'text' || input.type === '') {{
                        input.value = '{login}';
                        input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        input.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        return 'login_found';
                    }}
                }}
                return 'login_not_found';
            }}
        ''')
        
        await asyncio.sleep(1)
        
        # Вводим пароль через JS
        logger.info("⌨️ Ввод пароля...")
        await page.evaluate(f'''
            () => {{
                const inputs = document.querySelectorAll('input');
                for (let input of inputs) {{
                    if (input.type === 'password') {{
                        input.value = '{password}';
                        input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                        input.dispatchEvent(new Event('change', {{ bubbles: true }}));
                        return 'password_found';
                    }}
                }}
                return 'password_not_found';
            }}
        ''')
        
        await asyncio.sleep(1)
        
        # Поиск кнопки через JS
        logger.info("🖱️ Поиск кнопки...")
        button_found = await page.evaluate('''
            () => {
                const buttons = document.querySelectorAll('button');
                for (let button of buttons) {
                    if (button.textContent.includes('Войти') || button.textContent.includes('Login')) {
                        return true;
                    }
                }
                return false;
            }
        ''')
        
        if button_found:
            logger.info("✅ Кнопка найдена")
            # Кликаем через JS
            await page.evaluate('''
                () => {
                    const buttons = document.querySelectorAll('button');
                    for (let button of buttons) {
                        if (button.textContent.includes('Войти')) {
                            button.click();
                            return;
                        }
                    }
                }
            ''')
        else:
            logger.warning("⚠️ Кнопка не найдена, пробуем Enter")
            await page.keyboard.press("Enter")
        
        # Ждем авторизации
        logger.info("⏳ Ожидание авторизации...")
        await page.wait_for_load_state("networkidle", timeout=15000)
        await asyncio.sleep(5)
        
        # Сохраняем скриншот после входа
        await page.screenshot(path="data/debug/marathon_after.png")
        logger.info("📸 Скриншот: data/debug/marathon_after.png")
        
        # Проверка баланса
        logger.info("💰 Проверка баланса...")
        balance = await page.evaluate('''
            () => {
                const elements = document.querySelectorAll('*');
                for (let el of elements) {
                    const text = el.textContent;
                    if (text.includes('₽') || text.includes('RUB') || text.includes('Balance')) {
                        const numbers = text.match(/[\\d\\s,]+/);
                        if (numbers) {
                            return numbers[0].replace(/\\s/g, '').replace(/,/g, '.');
                        }
                    }
                }
                return null;
            }
        ''')
        
        if balance:
            logger.info(f"✅ БАЛАНС: {balance}₽")
        else:
            logger.warning("⚠️ Баланс не найден")
        
        # Оставляем браузер открытым!
        logger.info("✅ Браузер открыт для работы!")
        logger.info("💡 Закрой вручную когда закончишь")
        
        # Ждем пока пользователь закроет
        try:
            while browser.is_connected():
                await asyncio.sleep(1)
        except:
            pass
        
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        
        # Сохраняем скриншот ошибки
        await page.screenshot(path="data/debug/marathon_error.png")
        logger.info("📸 Скриншот ошибки: data/debug/marathon_error.png")
        
    finally:
        await browser.close()
        await playwright.stop()


if __name__ == "__main__":
    # ТЕСТОВЫЕ ДАННЫЕ (ЗАМЕНИ НА СВОИ!)
    TEST_LOGIN = ""  # ← ВПИШИ СЮДА
    TEST_PASSWORD = ""  # ← ВПИШИ СЮДА
    
    if not TEST_LOGIN or not TEST_PASSWORD:
        print("\n⚠️  ВПИШИ ДАННЫЕ В СКРИПТ!")
        print("\nОткрой test_marathon_auto.py и впиши:")
        print('TEST_LOGIN = "my_login"')
        print('TEST_PASSWORD = "my_password"')
    else:
        asyncio.run(test_marathon_login(TEST_LOGIN, TEST_PASSWORD))
