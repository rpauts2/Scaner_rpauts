"""
Session-Based Balance Checker
Быстрая проверка баланса с сохранением сессии
Ориентировано на forking стиль
"""
import asyncio
import json
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from loguru import logger
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import os


class SessionBalanceChecker:
    """Проверка баланса с сохранением сессии (как в forking)"""

    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}  # Сессии по аккаунтам
        self.sessions_dir = "data/sessions"
        os.makedirs(self.sessions_dir, exist_ok=True)

    async def initialize(self):
        """Инициализация браузера"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-gpu',
                '--no-sandbox',
                '--disable-dev-shm-usage'
            ]
        )
        logger.info("✅ Браузер инициализирован")

    async def close(self):
        """Закрытие"""
        # Сохраняем все сессии
        for account_id, context in self.contexts.items():
            await self._save_session(account_id, context)
        
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("✅ Закрыто")

    async def check_balance_fast(
        self,
        account_id: str,
        bookmaker: str,
        login: str,
        password: str,
        force_refresh: bool = False
    ) -> Optional[float]:
        """
        Быстрая проверка баланса С СОХРАНЕНИЕМ СЕССИИ
        
        Args:
            account_id: ID аккаунта
            bookmaker: БК
            login: Логин
            password: Пароль
            force_refresh: Принудительно обновить сессию
        
        Returns:
            Баланс
        """
        logger.info(f"📡 Проверка баланса {bookmaker} ({account_id})...")
        
        start_time = datetime.now()
        
        # Пытаемся загрузить сохраненную сессию
        if not force_refresh and account_id in self.contexts:
            context = self.contexts[account_id]
            balance = await self._get_balance_from_session(context, bookmaker)
            
            if balance:
                elapsed = (datetime.now() - start_time).total_seconds()
                logger.info(f"✅ Баланс из сессии: {balance}₽ ({elapsed:.2f} сек)")
                return balance
        
        # Сессии нет или устарела - логинимся
        context = await self._login_and_save_session(
            account_id, bookmaker, login, password
        )
        
        balance = await self._get_balance_from_session(context, bookmaker)
        
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"✅ Баланс: {balance}₽ ({elapsed:.2f} сек)")
        
        return balance

    async def _login_and_save_session(
        self,
        account_id: str,
        bookmaker: str,
        login: str,
        password: str
    ) -> BrowserContext:
        """Быстрый логин с сохранением сессии"""
        
        # Создаем новый контекст
        context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        
        page = await context.new_page()
        
        # URL для входа
        urls = self._get_bookmaker_urls(bookmaker)
        
        try:
            # Быстрый заход на страницу
            await page.goto(urls["login"], wait_until="domcontentloaded", timeout=10000)
            
            # Находим поля и быстро вводим
            await self._fast_fill(page, login, password, urls["selectors"])
            
            # Ждем пока пройдет авторизация
            await page.wait_for_load_state("networkidle", timeout=5000)
            await asyncio.sleep(2)
            
            # Проверяем что вошли
            balance = await self._get_balance_from_session(context, bookmaker)
            
            if balance:
                # Сохраняем сессию
                self.contexts[account_id] = context
                await self._save_session(account_id, context)
                logger.info(f"✅ Сессия сохранена для {account_id}")
            
            await page.close()
            return context
            
        except Exception as e:
            logger.error(f"❌ Ошибка входа: {e}")
            await page.close()
            await context.close()
            raise

    async def _fast_fill(self, page: Page, login: str, password: str, selectors: Dict):
        """Быстрое заполнение формы входа"""
        
        # Находим поля по селекторам (поддержка нескольких селекторов)
        login_input = None
        password_input = None
        submit_btn = None
        
        # Пробуем разные селекторы для login
        for selector in selectors["login"].split(", "):
            try:
                login_input = await page.query_selector(selector)
                if login_input:
                    break
            except:
                continue
        
        # Пробуем разные селекторы для password
        for selector in selectors["password"].split(", "):
            try:
                password_input = await page.query_selector(selector)
                if password_input:
                    break
            except:
                continue
        
        # Пробуем разные селекторы для submit
        for selector in selectors["submit"].split(", "):
            try:
                submit_btn = await page.query_selector(selector)
                if submit_btn:
                    break
            except:
                continue
        
        if login_input and password_input and submit_btn:
            # ОЧЕНЬ БЫСТРО вводим
            await login_input.fill(login)
            await password_input.fill(password)
            
            # Быстрый клик
            await submit_btn.click()
        else:
            # Логируем какие селекторы не сработали
            error_msg = f"Не найдены поля: login={login_input}, password={password_input}, submit={submit_btn}"
            logger.error(f"❌ {error_msg}")
            
            # Делаем скриншот для отладки
            await page.screenshot(path="data/debug_login_error.png")
            logger.error(f"📸 Скриншот сохранен: data/debug_login_error.png")
            
            raise Exception(error_msg)

    async def _get_balance_from_session(
        self,
        context: BrowserContext,
        bookmaker: str
    ) -> Optional[float]:
        """Получение баланса из сессии (БЫСТРО)"""
        
        try:
            page = await context.new_page()
            
            # URL баланса/настроек
            urls = self._get_bookmaker_urls(bookmaker)
            
            # Заходим сразу на страницу баланса/настроек
            await page.goto(urls["balance"], wait_until="domcontentloaded", timeout=5000)
            await asyncio.sleep(1)  # Минимальная задержка
            
            # Ищем баланс по селекторам
            balance = await self._find_balance_on_page(page, bookmaker)
            
            await page.close()
            
            return balance
            
        except Exception as e:
            logger.debug(f"Не удалось получить баланс из сессии: {e}")
            return None

    async def _find_balance_on_page(self, page: Page, bookmaker: str) -> Optional[float]:
        """Быстрый поиск баланса на странице"""
        
        selectors = self._get_balance_selectors(bookmaker)
        
        for selector in selectors:
            try:
                element = await page.query_selector(selector)
                if element:
                    text = await element.text_content()
                    balance = self._parse_balance(text)
                    if balance and balance > 0:
                        return balance
            except:
                continue
        
        return None

    async def _save_session(self, account_id: str, context: BrowserContext):
        """Сохранение сессии на диск"""
        try:
            state = await context.storage_state()
            
            filepath = os.path.join(self.sessions_dir, f"{account_id}.json")
            with open(filepath, 'w') as f:
                json.dump(state, f)
            
            logger.debug(f"💾 Сессия сохранена: {filepath}")
            
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения сессии: {e}")

    async def _load_session(self, account_id: str) -> Optional[Dict]:
        """Загрузка сохраненной сессии"""
        try:
            filepath = os.path.join(self.sessions_dir, f"{account_id}.json")
            
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    return json.load(f)
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки сессии: {e}")
            return None

    def _get_bookmaker_urls(self, bookmaker: str) -> Dict:
        """URL для БК"""
        urls = {
            "marathon": {
                "login": "https://www.marathonbet.ru/ru/login",
                "balance": "https://www.marathonbet.ru/ru/mybets",
                "selectors": {
                    "login": "input[name='username'], #username, input[type='text']",
                    "password": "input[name='password'], #password, input[type='password']",
                    "submit": "button[type='submit'], .login-btn, button.login"
                }
            },
            "fonbet": {
                "login": "https://fonbet.ru",
                "balance": "https://fonbet.ru/my-bets",
                "selectors": {
                    "login": "input[name='login'], #login, input[type='text']",
                    "password": "input[name='password'], #password, input[type='password']",
                    "submit": "button[type='submit'], .login-btn"
                }
            },
            "pinnacle": {
                "login": "https://www.pinnacle.com/ru/login",
                "balance": "https://www.pinnacle.com/ru/account/balance",
                "selectors": {
                    "login": "input[type='text']",
                    "password": "input[type='password']",
                    "submit": "button[type='submit']"
                }
            }
        }
        
        return urls.get(bookmaker, urls["marathon"])

    def _get_balance_selectors(self, bookmaker: str) -> List[str]:
        """Селекторы баланса"""
        selectors = {
            "marathon": [
                ".balance-amount",
                "[data-testid='balance']",
                ".header-balance",
                ".account-balance"
            ],
            "fonbet": [
                ".balance-value",
                ".account-balance",
                ".header-balance"
            ],
            "pinnacle": [
                ".balance",
                "#balance",
                ".account-balance"
            ]
        }
        
        return selectors.get(bookmaker, selectors["marathon"])

    def _parse_balance(self, text: str) -> Optional[float]:
        """Парсинг баланса"""
        import re
        
        if not text:
            return None
        
        text = text.strip()
        
        patterns = [
            r'([\d\s,]+)\s*₽',
            r'([\d\s,]+)\s*USD',
            r'([\d\s,]+)\s*EUR',
            r'Balance:\s*([\d\s,]+)',
            r'([\d\s,]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                number_str = match.group(1).replace(' ', '').replace(',', '.')
                try:
                    balance = float(number_str)
                    if 0 < balance < 1000000:
                        return balance
                except:
                    continue
        
        return None


# Глобальный чекер
session_balance_checker = SessionBalanceChecker()
