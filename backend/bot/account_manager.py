"""
Account Manager
Автоматическая авторизация и проверка баланса (как в Forking)
"""
import asyncio
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from datetime import datetime
from loguru import logger
import re
from typing import Optional, Dict, Any


class AccountManager:
    """Менеджер аккаунтов - авто-авторизация и проверка баланса"""

    def __init__(self, account_data: Dict[str, Any]):
        """
        Инициализация
        
        Args:
            account_data: Данные аккаунта
                {
                    "id": 1,
                    "bk_name": "marathon",
                    "login": "my_login",
                    "password": "my_password",
                    "proxy": None,
                    "balance": 0.0
                }
        """
        self.acc = account_data
        self.proxy = {"server": self.acc['proxy']} if self.acc.get('proxy') else None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None

    async def initialize(self):
        """Инициализация браузера"""
        playwright = await async_playwright().start()
        
        self.browser = await playwright.chromium.launch(
            headless=False,  # Видимый браузер (как в Forking)
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-gpu",
                "--no-sandbox"
            ]
        )
        
        # Контекст с proxy и user-agent
        self.context = await self.browser.new_context(
            proxy=self.proxy,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        
        self.page = await self.context.new_page()
        
        logger.info(f"🚀 Браузер запущен для {self.acc['bk_name']}")

    async def close(self):
        """Закрытие браузера"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        logger.info(f"✅ Браузер закрыт для {self.acc['bk_name']}")

    async def login_and_check(self) -> Optional[float]:
        """
        Вход в аккаунт и проверка баланса
        
        Returns:
            Баланс или None
        """
        logger.info(f"🚀 [LOGIN] Заходим в {self.acc['bk_name']}...")
        
        try:
            bk_name = self.acc['bk_name']
            
            if bk_name == "marathon":
                await self._login_marathon()
                balance = await self._get_marathon_balance()
            elif bk_name == "fonbet":
                await self._login_fonbet()
                balance = await self._get_fonbet_balance()
            elif bk_name == "pinnacle":
                await self._login_pinnacle()
                balance = await self._get_pinnacle_balance()
            else:
                logger.error(f"❌ Неизвестная БК: {bk_name}")
                return None
            
            if balance is not None:
                logger.info(f"💰 [BALANCE] {bk_name}: {balance:,.2f}₽")
                
                # Проверка лимитов
                await self._check_limits()
            
            return balance
            
        except Exception as e:
            logger.error(f"❌ [ERROR] Ошибка входа: {e}")
            return None

    async def _login_marathon(self):
        """Вход в Marathonbet"""
        page = self.page
        
        # Заход на страницу входа
        await page.goto("https://www.marathonbet.ru/ru/login.htm", wait_until="domcontentloaded")
        await asyncio.sleep(2)
        
        # Вводим логин и пароль
        logger.info("⌨️ Ввод логина...")
        await page.fill('input[name="username"]', self.acc['login'])
        
        logger.info("⌨️ Ввод пароля...")
        await page.fill('input[name="password"]', self.acc['password'])
        
        # Клик по кнопке "Войти"
        logger.info("🖱️ Клик Войти...")
        await page.click('button[type="submit"]')
        
        # Ждем загрузки
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(3)
        
        logger.info("✅ Вход выполнен")

    async def _get_marathon_balance(self) -> Optional[float]:
        """Получение баланса Marathonbet"""
        page = self.page
        
        try:
            # Пробуем разные селекторы
            selectors = [
                "#auth_balance",
                ".balance-amount",
                "[class*='balance']",
                "[data-testid='balance']"
            ]
            
            for selector in selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        text = await element.text_content()
                        balance = self._parse_balance(text)
                        if balance:
                            return balance
                except:
                    continue
            
            # Если не нашли - пробуем через XPath
            try:
                element = await page.query_selector("xpath=//div[contains(text(), '₽')]")
                if element:
                    text = await element.text_content()
                    balance = self._parse_balance(text)
                    if balance:
                        return balance
            except:
                pass
            
            logger.error("❌ Не удалось найти баланс")
            return None
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения баланса: {e}")
            return None

    async def _login_fonbet(self):
        """Вход в Fonbet"""
        page = self.page
        
        await page.goto("https://fonbet.ru", wait_until="domcontentloaded")
        await asyncio.sleep(2)
        
        # Ищем кнопку входа
        login_btn = await page.query_selector(".login-btn")
        if login_btn:
            await login_btn.click()
            await asyncio.sleep(2)
        
        # Вводим данные
        await page.fill('input[name="login"]', self.acc['login'])
        await page.fill('input[name="password"]', self.acc['password'])
        
        # Клик Войти
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(3)

    async def _get_fonbet_balance(self) -> Optional[float]:
        """Получение баланса Fonbet"""
        page = self.page
        
        try:
            element = await page.query_selector(".balance-value")
            if element:
                text = await element.text_content()
                return self._parse_balance(text)
            return None
        except:
            return None

    async def _login_pinnacle(self):
        """Вход в Pinnacle"""
        page = self.page
        
        await page.goto("https://www.pinnacle.com/ru/login", wait_until="domcontentloaded")
        await asyncio.sleep(2)
        
        await page.fill('input[type="text"]', self.acc['login'])
        await page.fill('input[type="password"]', self.acc['password'])
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(3)

    async def _get_pinnacle_balance(self) -> Optional[float]:
        """Получение баланса Pinnacle"""
        page = self.page
        
        try:
            element = await page.query_selector(".balance")
            if element:
                text = await element.text_content()
                return self._parse_balance(text)
            return None
        except:
            return None

    async def _check_limits(self):
        """Проверка лимитов (спец-фишка как в Forking)"""
        logger.info("🔍 Проверка лимитов...")
        
        page = self.page
        bk_name = self.acc['bk_name']
        
        try:
            # Заходим в популярный матч (например, АПЛ)
            if bk_name == "marathon":
                await page.goto("https://www.marathonbet.ru/ru/betting/Prematch/Football/England/Premier+League", wait_until="domcontentloaded")
                await asyncio.sleep(3)
                
                # Кликаем на первый матч
                match = await page.query_selector(".event-row")
                if match:
                    await match.click()
                    await asyncio.sleep(2)
                    
                    # Вводим 100000 в купон
                    stake_input = await page.query_selector("input[class*='stake']")
                    if stake_input:
                        await stake_input.fill("100000")
                        await asyncio.sleep(2)
                        
                        # Считываем макс. ставку
                        max_stake_elem = await page.query_selector("[class*='max-stake']")
                        if max_stake_elem:
                            text = await max_stake_elem.text_content()
                            max_stake = self._parse_balance(text)
                            
                            if max_stake and max_stake < 1000:  # Если порезан
                                logger.warning(f"⚠️ ЛИМИТ ПОРЕЗАН: {max_stake}₽")
                                # TODO: Сохранить в БД
                            else:
                                logger.info(f"✅ Лимит в норме: {max_stake}₽")
                                
        except Exception as e:
            logger.debug(f"Проверка лимитов: {e}")

    def _parse_balance(self, text: str) -> Optional[float]:
        """Парсинг баланса из текста"""
        if not text:
            return None
        
        # Удаляем лишние символы
        text = text.strip()
        
        # Ищем число с валютой
        patterns = [
            r'([\d\s,]+)\s*₽',
            r'([\d\s,]+)\s*RUB',
            r'([\d\s,]+)\s*USD',
            r'([\d\s,]+)\s*EUR',
            r'([\d\s,]+)'
        ]
        
        import re
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                number_str = match.group(1).replace(' ', '').replace(',', '.')
                try:
                    balance = float(number_str)
                    if 0 < balance < 10000000:  # Проверка на адекватность
                        return balance
                except:
                    continue
        
        return None


# Глобальный менеджер
account_manager = None


def get_account_manager(account_data: Dict[str, Any]) -> AccountManager:
    """Получение менеджера аккаунтов"""
    global account_manager
    
    if account_manager is None:
        account_manager = AccountManager(account_data)
    
    return account_manager
