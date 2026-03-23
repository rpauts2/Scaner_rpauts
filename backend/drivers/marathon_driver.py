"""
Marathonbet Driver
Драйвер для Марафонбет
"""
import asyncio
from typing import Optional
from playwright.async_api import Page, BrowserContext
from loguru import logger

from .base_driver import BaseBookmakerDriver, register_driver


@register_driver("marathon")
class MarathonDriver(BaseBookmakerDriver):
    """Драйвер для Marathonbet"""
    
    BOOKMAKER_NAME = "marathon"
    
    # Селекторы для Марафон
    SELECTORS = {
        "home_url": "https://www.marathonbet.ru/ru/",
        "login_url": "https://www.marathonbet.ru/ru/login.htm",
        "balance_url": "https://www.marathonbet.ru/ru/mybets",
        
        # Кнопка входа на главной
        "login_button": "a[href*='login'], button:has-text('Войти'), .login-btn",
        
        # Поля ввода
        "username_field": "input[name='username'], input[id='username'], input[placeholder*='Логин'], input[placeholder*='Login'], input[type='text']",
        "password_field": "input[name='password'], input[id='password'], input[type='password']",
        
        # Кнопка отправки
        "submit_button": "button[type='submit'], button:has-text('Войти'), .login-button",
        
        # Баланс
        "balance_element": "#auth_balance, .balance-amount, [class*='balance'], [data-testid='balance']",
        
        # Ставки
        "bet_input": "input[class*='stake'], .coupon-stake-input, input[type='number']",
        "max_stake_element": "[class*='max-stake'], [class*='max_bet']"
    }
    
    # Настройки
    NEEDS_SMS = False
    NEEDS_CAPTCHA = False
    NEEDS_2FA = False
    BALANCE_NEEDS_CLICK = False
    
    def __init__(self, page: Page, context: BrowserContext):
        super().__init__(page, context)
        logger.info("🏃 Marathonbet драйвер активирован")
    
    async def login(self, username: str, password: str) -> bool:
        """Вход в аккаунт Марафон"""
        try:
            logger.info("🏃 Вход в Marathonbet...")
            
            # Заходим на главную
            logger.info("🌐 Заход на главную страницу...")
            await self.page.goto(self.SELECTORS["home_url"], wait_until="domcontentloaded", timeout=15000)
            await asyncio.sleep(3)
            
            # Ищем кнопку входа
            logger.info("🖱️ Поиск кнопки 'Войти'...")
            login_btn = await self.page.query_selector(self.SELECTORS["login_button"])
            
            if login_btn:
                logger.info("✅ Кнопка найдена, кликаем...")
                await login_btn.click()
                await asyncio.sleep(3)  # Ждем форму входа
            else:
                logger.warning("⚠️ Кнопка не найдена, пробуем перейти на /login.htm")
                await self.page.goto(self.SELECTORS["login_url"], wait_until="domcontentloaded")
                await asyncio.sleep(2)
            
            # Ищем поле логина
            logger.info("🔍 Поиск поля логина...")
            username_field = await self._find_username_field()
            
            if not username_field:
                logger.error("❌ Поле логина не найдено!")
                await self.page.screenshot(path="data/debug/marathon_no_username.png")
                return False
            
            # Ищем поле пароля
            logger.info("🔍 Поиск поля пароля...")
            password_field = await self.page.query_selector(self.SELECTORS["password_field"])
            
            if not password_field:
                logger.error("❌ Поле пароля не найдено!")
                return False
            
            # Вводим данные
            logger.info("⌨️ Ввод логина...")
            await username_field.fill(username)
            await asyncio.sleep(0.5)
            
            logger.info("⌨️ Ввод пароля...")
            await password_field.fill(password)
            await asyncio.sleep(0.5)
            
            # Ищем кнопку отправки
            logger.info("🖱️ Поиск кнопки отправки...")
            submit_btn = await self.page.query_selector(self.SELECTORS["submit_button"])
            
            if submit_btn:
                logger.info("✅ Клик по кнопке входа...")
                await submit_btn.click()
            else:
                logger.warning("⚠️ Кнопка не найдена, жмем Enter")
                await password_field.press("Enter")
            
            # Ждем авторизации
            logger.info("⏳ Ожидание авторизации...")
            await self.page.wait_for_load_state("networkidle", timeout=10000)
            await asyncio.sleep(3)
            
            logger.info("✅ Вход выполнен!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка входа: {e}")
            return False
    
    async def _find_username_field(self) -> Optional:
        """Поиск поля логина с множеством вариантов"""
        selectors = [
            "input[name='username']",
            "input[id='username']",
            "input[placeholder*='Логин']",
            "input[placeholder*='Login']",
            "input[type='text']",
            "#username",
            "input[name='login']",
            "input[id='login']",
            "#login",
            "input[autocomplete='username']",
            "input[name*='user']",
            "input[id*='user']"
        ]
        
        for selector in selectors:
            try:
                element = await self.page.query_selector(selector)
                if element:
                    logger.debug(f"✅ Найдено поле: {selector}")
                    return element
            except:
                continue
        
        # Пробуем XPath
        xpath_selectors = [
            "//input[@type='text']",
            "//input[contains(@name, 'user')]",
            "//input[contains(@name, 'login')]"
        ]
        
        for xpath in xpath_selectors:
            try:
                element = await self.page.query_selector(f"xpath={xpath}")
                if element:
                    logger.debug(f"✅ Найдено через XPath: {xpath}")
                    return element
            except:
                continue
        
        # Резервный вариант - первый text input
        try:
            all_inputs = await self.page.query_selector_all("input")
            for inp in all_inputs:
                type_attr = await inp.get_attribute("type")
                if type_attr == "text":
                    logger.debug("✅ Найдено первое text поле")
                    return inp
        except:
            pass
        
        return None
    
    async def get_balance(self) -> Optional[float]:
        """Получение баланса"""
        try:
            logger.info("💰 Поиск баланса...")
            
            balance_elem = await self.page.query_selector(self.SELECTORS["balance_element"])
            
            if balance_elem:
                text = await balance_elem.text_content()
                balance = self._parse_number(text)
                
                if balance:
                    logger.info(f"✅ Баланс: {balance:,.2f}₽")
                    return balance
            
            logger.warning("⚠️ Баланс не найден")
            return None
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения баланса: {e}")
            return None
