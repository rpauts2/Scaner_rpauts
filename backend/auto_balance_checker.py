"""
Auto Balance Checker
Полностью автоматическая проверка баланса
Сам находит селекторы, сам тестирует
"""
import asyncio
import json
from typing import Dict, List, Optional
from datetime import datetime
from loguru import logger
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import os


class AutoBalanceChecker:
    """Автоматическая проверка баланса (полностью автономная)"""

    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.sessions_dir = "data/sessions"
        self.debug_dir = "data/debug"
        os.makedirs(self.sessions_dir, exist_ok=True)
        os.makedirs(self.debug_dir, exist_ok=True)

    async def initialize(self):
        """Инициализация"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-gpu',
                '--no-sandbox'
            ]
        )
        logger.info("✅ Браузер запущен")

    async def close(self):
        """Закрытие"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("✅ Закрыто")

    async def check_and_save_balance(
        self,
        account_id: str,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """
        Проверка баланса с автоматическим поиском селекторов
        
        Args:
            account_id: ID аккаунта
            bookmaker: БК
            login: Логин
            password: Пароль
        
        Returns:
            Баланс или None
        """
        logger.info(f"📡 Проверка {bookmaker} ({account_id})...")
        
        start_time = datetime.now()
        
        try:
            # Создаем контекст
            context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            
            page = await context.new_page()
            
            # Получаем URL для БК
            urls = self._get_urls(bookmaker)
            
            # Заходим на ГЛАВНУЮ страницу (не на login!)
            logger.info(f"🌐 Заход на {urls['home']}")
            await page.goto(urls["home"], wait_until="domcontentloaded", timeout=15000)
            await asyncio.sleep(3)  # Ждем загрузки
            
            # Сохраняем скриншот
            await page.screenshot(path=f"{self.debug_dir}/{bookmaker}_main_page.png")
            logger.info(f"📸 Скриншот: {self.debug_dir}/{bookmaker}_main_page.png")
            
            # Для Marathonbet - кликаем кнопку "Войти" в правом верхнем углу
            if bookmaker == "marathon":
                logger.info("🖱️ Поиск кнопки 'Войти'...")
                
                # Ищем кнопку через JavaScript
                login_button_found = await page.evaluate('''
                    () => {
                        const buttons = document.querySelectorAll('button, a, div[onclick]');
                        for (let btn of buttons) {
                            const text = btn.textContent.toLowerCase();
                            if (text.includes('войти') || text.includes('login')) {
                                btn.click();
                                return true;
                            }
                        }
                        return false;
                    }
                ''')
                
                if login_button_found:
                    logger.info("✅ Кнопка 'Войти' найдена и нажата!")
                    await asyncio.sleep(3)  # Ждем открытия формы входа
                else:
                    logger.warning("⚠️ Кнопка 'Войти' не найдена, пробуем перейти на /login.htm")
                    await page.goto(urls["login"], wait_until="domcontentloaded")
                    await asyncio.sleep(2)
            
            # Теперь ищем поля логина/пароля
            logger.info("🔍 Поиск полей входа...")
            
            # Для разных БК - разные селекторы
            if bookmaker == "marathon":
                # Конкретные селекторы для Marathonbet
                login_field = await self._find_marathon_field(page, "login")
                password_field = await self._find_marathon_field(page, "password")
                submit_btn = await self._find_marathon_field(page, "submit", is_button=True)
            else:
                # Универсальный поиск
                login_field = await self._auto_find_field(page, ["username", "login", "email"])
                password_field = await self._auto_find_field(page, ["password", "passwd", "pwd"])
                submit_btn = await self._auto_find_field(page, ["submit", "login", "signin", "enter"], is_button=True)
            
            if not login_field or not password_field:
                logger.error(f"❌ Не найдены поля для {bookmaker}")
                await page.screenshot(path=f"{self.debug_dir}/{bookmaker}_no_fields.png")
                await page.close()
                await context.close()
                return None
            
            # Быстро вводим
            logger.info("⚡ Ввод логина/пароля...")
            await login_field.fill(login)
            await password_field.fill(password)
            
            if submit_btn:
                await submit_btn.click()
            else:
                # Если кнопки нет - жмем Enter
                await password_field.press("Enter")
            
            # Ждем авторизации
            logger.info("⏳ Ожидание авторизации...")
            await page.wait_for_load_state("networkidle", timeout=10000)
            await asyncio.sleep(3)
            
            # Сохраняем скриншот после входа
            await page.screenshot(path=f"{self.debug_dir}/{bookmaker}_after_login.png")
            
            # Ищем баланс
            logger.info("💰 Поиск баланса...")
            balance = await self._auto_find_balance(page, bookmaker)
            
            if balance:
                logger.info(f"✅ Баланс: {balance}₽")
                
                # Сохраняем сессию
                await self._save_session(account_id, context)
            
            await page.close()
            await context.close()
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(f"⏱️ Проверка заняла {elapsed:.2f} сек")
            
            return balance
            
        except Exception as e:
            logger.error(f"❌ Ошибка: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None

    async def _find_marathon_field(self, page: Page, field_type: str, is_button: bool = False) -> Optional:
        """Поиск полей специально для Marathonbet"""
        
        if field_type == "login":
            # МНОГО вариантов для логина!
            selectors = [
                "input[name='username']",
                "input[id='username']",
                "input[placeholder='Логин']",
                "input[placeholder='Login']",
                "input[type='text']",
                "#username",
                ".username",
                "input[name='login']",
                "input[id='login']",
                "#login",
                ".login",
                "input[autocomplete='username']",
                "input[name*='user']",
                "input[id*='user']",
                "input[name*='login']",
                "input[id*='login']"
            ]
        elif field_type == "password":
            selectors = [
                "input[name='password']",
                "input[id='password']",
                "input[placeholder='Пароль']",
                "input[placeholder='Password']",
                "input[type='password']",
                "#password",
                ".password",
                "input[autocomplete='current-password']"
            ]
        elif is_button:
            selectors = [
                "button[type='submit']",
                "button:has-text('Войти')",
                "button:has-text('Login')",
                ".login-btn",
                "#login-btn",
                "button[class*='login']",
                "button[class*='submit']",
                "input[type='submit']"
            ]
        else:
            selectors = []
        
        # Пробуем обычные селекторы
        for selector in selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    logger.debug(f"✅ Marathon {field_type}: {selector}")
                    return element
            except:
                continue
        
        # Пробуем XPath
        try:
            if field_type == "login":
                xpath_selectors = [
                    "//input[@type='text']",
                    "//input[contains(@name, 'user')]",
                    "//input[contains(@name, 'login')]",
                    "//input[contains(@placeholder, 'Логин')]",
                    "//input[contains(@placeholder, 'Login')]"
                ]
            elif field_type == "password":
                xpath_selectors = [
                    "//input[@type='password']"
                ]
            elif is_button:
                xpath_selectors = [
                    "//button[@type='submit']",
                    "//button[contains(text(), 'Войти')]",
                    "//button[contains(text(), 'Login')]"
                ]
            else:
                return None
            
            for xpath in xpath_selectors:
                try:
                    element = await page.query_selector(f"xpath={xpath}")
                    if element:
                        logger.debug(f"✅ Marathon {field_type} через XPath: {xpath}")
                        return element
                except:
                    continue
        except:
            pass
        
        # Если совсем не нашли - пробуем найти ВСЕ input и вернуть первый подходящий
        try:
            if field_type == "login":
                all_inputs = await page.query_selector_all("input")
                for inp in all_inputs:
                    type_attr = await inp.get_attribute("type")
                    if type_attr == "text":
                        logger.debug(f"✅ Marathon login: первый text input")
                        return inp
            elif field_type == "password":
                all_inputs = await page.query_selector_all("input")
                for inp in all_inputs:
                    type_attr = await inp.get_attribute("type")
                    if type_attr == "password":
                        logger.debug(f"✅ Marathon password: первый password input")
                        return inp
        except:
            pass
        
        return None

    async def _auto_find_field(
        self,
        page: Page,
        names: List[str],
        is_button: bool = False
    ) -> Optional:
        """Автоматический поиск поля по названиям"""
        
        for name in names:
            try:
                # Пробуем разные селекторы
                selectors = [
                    f"input[name*='{name}' i]",
                    f"input[id*='{name}' i]",
                    f"input[placeholder*='{name}' i]",
                    f"input[name='{name}']",
                    f"input[id='{name}']",
                    f"#{name}",
                    f".{name}"
                ]
                
                if is_button:
                    selectors = [
                        f"button:has-text('{name}')",
                        f"button[type='submit']",
                        f"input[type='submit']",
                        f"button[class*='submit']",
                        f"button[class*='login']",
                        f".login-btn",
                        "#login-btn"
                    ]
                
                for selector in selectors:
                    try:
                        element = await page.query_selector(selector)
                        if element:
                            logger.debug(f"✅ Найдено: {selector}")
                            return element
                    except:
                        continue
                        
            except:
                continue
        
        # Если не нашли обычными методами - пробуем через XPath
        try:
            if not is_button:
                # Ищем input с нужным name или id
                xpath_selectors = [
                    f"//input[contains(@name, '{name}')]",
                    f"//input[contains(@id, '{name}')]",
                    f"//input[@type='text']",
                    f"//input[@type='password']"
                ]
                
                for xpath in xpath_selectors:
                    try:
                        element = await page.query_selector(f"xpath={xpath}")
                        if element:
                            logger.debug(f"✅ Найдено через XPath: {xpath}")
                            return element
                    except:
                        continue
            else:
                # Для кнопок
                xpath_selectors = [
                    "//button[contains(text(), 'Войти')]",
                    "//button[contains(text(), 'Login')]",
                    "//button[@type='submit']"
                ]
                
                for xpath in xpath_selectors:
                    try:
                        element = await page.query_selector(f"xpath={xpath}")
                        if element:
                            logger.debug(f"✅ Найдено через XPath: {xpath}")
                            return element
                    except:
                        continue
        except:
            pass
        
        return None

    async def _auto_find_balance(self, page: Page, bookmaker: str) -> Optional[float]:
        """Автоматический поиск баланса"""
        
        # Пробуем разные селекторы
        selectors = [
            ".balance",
            ".account-balance",
            "[class*='balance']",
            "[data-testid='balance']",
            "#balance"
        ]
        
        for selector in selectors:
            try:
                elements = await page.query_selector_all(selector)
                for element in elements:
                    text = await element.text_content()
                    balance = self._parse_balance(text)
                    if balance and balance > 0:
                        logger.debug(f"✅ Баланс найден: {balance}₽")
                        return balance
            except:
                continue
        
        # Если не нашли - ищем по тексту
        try:
            balance_elem = await page.query_selector("text=баланс")
            if balance_elem:
                text = await balance_elem.text_content()
                balance = self._parse_balance(text)
                if balance and balance > 0:
                    return balance
        except:
            pass
        
        return None

    def _parse_balance(self, text: str) -> Optional[float]:
        """Парсинг баланса из текста"""
        import re
        
        if not text:
            return None
        
        text = text.strip()
        
        patterns = [
            r'([\d\s,]+)\s*₽',
            r'([\d\s,]+)\s*USD',
            r'([\d\s,]+)\s*EUR',
            r'([\d\s,]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                number_str = match.group(1).replace(' ', '').replace(',', '.')
                try:
                    balance = float(number_str)
                    if 0 < balance < 1000000:
                        return balance
                except:
                    continue
        
        return None

    async def _save_session(self, account_id: str, context: BrowserContext):
        """Сохранение сессии"""
        try:
            state = await context.storage_state()
            filepath = f"{self.sessions_dir}/{account_id}.json"
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False)
            
            logger.info(f"💾 Сессия сохранена: {filepath}")
            
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения сессии: {e}")

    def _get_urls(self, bookmaker: str) -> Dict:
        """URL для БК"""
        urls = {
            "marathon": {
                "home": "https://www.marathonbet.ru/ru/",
                "login": "https://www.marathonbet.ru/ru/login.htm",
                "balance": "https://www.marathonbet.ru/ru/mybets"
            },
            "fonbet": {
                "home": "https://fonbet.ru",
                "login": "https://fonbet.ru",
                "balance": "https://fonbet.ru/my-bets"
            },
            "pinnacle": {
                "home": "https://www.pinnacle.com/ru",
                "login": "https://www.pinnacle.com/ru/login",
                "balance": "https://www.pinnacle.com/ru/account/balance"
            }
        }
        
        return urls.get(bookmaker, urls["marathon"])


# Глобальный чекер
auto_checker = AutoBalanceChecker()
