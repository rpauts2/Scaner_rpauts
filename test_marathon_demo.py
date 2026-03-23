"""
Marathonbet Demo Test
Тест без реальных данных - просто открывает браузер
"""
import asyncio
from playwright.async_api import async_playwright
from loguru import logger
import sys

logger.remove()
logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>", level="INFO")


async def demo_test():
    """Демо тест - открывает браузер и заходит на Marathon"""
    
    logger.info("🚀 ЗАПУСК ДЕМО ТЕСТА...")
    logger.info("💡 Браузер откроется и зайдет на Marathonbet")
    logger.info("💡 Через 10 секунд закроется автоматически")
    
    playwright = await async_playwright().start()
    
    browser = await playwright.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled"]
    )
    
    page = await browser.new_page()
    
    try:
        logger.info("🌐 Заход на Marathonbet...")
        await page.goto("https://www.marathonbet.ru/ru/", wait_until="domcontentloaded")
        await asyncio.sleep(3)
        
        logger.info("✅ Страница загружена!")
        logger.info("📸 Делаю скриншот...")
        
        await page.screenshot(path="data/debug/marathon_demo.png")
        logger.info("📸 Скриншот: data/debug/marathon_demo.png")
        
        # Поиск полей
        logger.info("🔍 Поиск полей входа...")
        
        fields = await page.evaluate('''
            () => {
                const inputs = document.querySelectorAll('input');
                const found = [];
                for (let input of inputs) {
                    found.push({
                        type: input.type,
                        name: input.name,
                        id: input.id,
                        placeholder: input.placeholder,
                        class: input.className
                    });
                }
                return found;
            }
        ''')
        
        logger.info(f"✅ Найдено полей: {len(fields)}")
        
        for i, field in enumerate(fields[:10]):  # Первые 10
            logger.info(f"   {i+1}. type={field['type']}, name={field['name']}, id={field['id']}")
        
        logger.info("⏳ Жду 10 секунд...")
        await asyncio.sleep(10)
        
        logger.info("✅ ДЕМО ТЕСТ ЗАВЕРШЕН!")
        
    except Exception as e:
        logger.error(f"❌ Ошибка: {e}")
        
    finally:
        await browser.close()
        await playwright.stop()
        logger.info("✅ Браузер закрыт")


if __name__ == "__main__":
    asyncio.run(demo_test())
