"""
Auto Balance Checker v2
Использует архитектуру драйверов
"""
import asyncio
from typing import Optional
from datetime import datetime
from loguru import logger
from playwright.async_api import async_playwright, Browser, BrowserContext

# Импорт драйверов
from backend.drivers import get_driver


class AutoBalanceCheckerV2:
    """Проверка баланса с драйверами"""

    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None

    async def initialize(self):
        """Инициализация"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Видимый браузер для отладки!
            args=['--disable-blink-features=AutomationControlled']
        )
        logger.info("✅ Браузер запущен")

    async def close(self):
        """Закрытие"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("✅ Закрыто")

    async def check_balance(
        self,
        account_id: str,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """
        Проверка баланса через драйвер
        
        Args:
            account_id: ID аккаунта
            bookmaker: БК
            login: Логин
            password: Пароль
        
        Returns:
            Баланс
        """
        logger.info(f"📡 Проверка {bookmaker} ({account_id})...")
        
        try:
            context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080}
            )
            
            page = await context.new_page()
            
            # Получаем драйвер
            driver = get_driver(bookmaker, page, context)
            
            if not driver:
                logger.error(f"❌ Драйвер для {bookmaker} не найден")
                return None
            
            # Вход
            success = await driver.login(login, password)
            
            if not success:
                logger.error("❌ Вход не выполнен")
                return None
            
            # Баланс
            balance = await driver.get_balance()
            
            await page.close()
            await context.close()
            
            if balance:
                logger.info(f"✅ БАЛАНС: {balance:,.2f}₽")
            
            return balance
            
        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
            return None


# Глобальный
auto_checker_v2 = AutoBalanceCheckerV2()
