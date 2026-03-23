"""
Fast Bookmaker Balance Checker
Быстрая проверка баланса через API/Парсинг
Оптимизировано для скорости
"""
import asyncio
from typing import Dict, List, Optional
from loguru import logger
import aiohttp
from playwright.async_api import async_playwright, Page, Browser


class FastBalanceChecker:
    """Быстрая проверка баланса"""

    # Приоритет методов проверки (быстрый → медленный)
    CHECK_METHODS = ["api", "mobile_api", "web_parse"]

    # API endpoints БК (если есть)
    API_ENDPOINTS = {
        "marathon": {
            "balance": "https://www.marathonbet.ru/api/balance",
            "mobile": "https://m.marathonbet.ru/api/account/balance"
        },
        "fonbet": {
            "balance": "https://fonbet.ru/api/client/profile/balance",
            "mobile": "https://m.fonbet.ru/api/balance"
        },
        "pinnacle": {
            "balance": "https://api.pinnacle.com/v1/account/balance",
            "mobile": None
        }
    }

    # Селекторы для быстрой проверки
    FAST_SELECTORS = {
        "marathon": [
            ".balance-amount",  # Основной
            "[data-testid='balance']",  # Тестовый
            ".header-balance"  # В шапке
        ],
        "fonbet": [
            ".balance-value",  # Основной
            ".account-balance",  # В аккаунте
            ".header-balance"  # В шапке
        ],
        "pinnacle": [
            ".balance",  # Основной
            "#balance"  # По ID
        ]
    }

    def __init__(self):
        self.session = None
        self.browser = None
        self.playwright = None

    async def initialize(self):
        """Быстрая инициализация"""
        # Создаем HTTP сессию для API запросов
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=10),
            headers={
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X)'
            }
        )
        logger.info("✅ HTTP сессия инициализирована")

    async def close(self):
        """Закрытие"""
        if self.session:
            await self.session.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def check_balance_fast(
        self,
        bookmaker: str,
        login: str,
        password: str,
        use_browser: bool = True
    ) -> Optional[float]:
        """
        Быстрая проверка баланса
        
        Args:
            bookmaker: Название БК
            login: Логин
            password: Пароль
            use_browser: Использовать браузер (если API не работает)
        
        Returns:
            Баланс или None
        """
        logger.info(f"📡 Проверка баланса {bookmaker}...")
        
        # Метод 1: API запрос (самый быстрый)
        if "api" in self.CHECK_METHODS:
            balance = await self._check_via_api(bookmaker, login, password)
            if balance:
                logger.info(f"✅ Баланс через API: {balance}₽")
                return balance
        
        # Метод 2: Mobile API (быстрый)
        if "mobile_api" in self.CHECK_METHODS:
            balance = await self._check_via_mobile_api(bookmaker, login, password)
            if balance:
                logger.info(f"✅ Баланс через Mobile API: {balance}₽")
                return balance
        
        # Метод 3: Browser parse (медленный но надежный)
        if use_browser:
            balance = await self._check_via_browser(bookmaker, login, password)
            if balance:
                logger.info(f"✅ Баланс через Browser: {balance}₽")
                return balance
        
        logger.warning(f"⚠️ Баланс не найден для {bookmaker}")
        return None

    async def _check_via_api(
        self,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """Проверка через API (самый быстрый способ)"""
        try:
            endpoint = self.API_ENDPOINTS.get(bookmaker, {}).get("balance")
            if not endpoint:
                return None
            
            # Попытка получить баланс через API
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    data = await response.json()
                    balance = data.get('balance', data.get('amount', 0))
                    return float(balance) if balance else None
        except Exception as e:
            logger.debug(f"API check failed for {bookmaker}: {e}")
            return None

    async def _check_via_mobile_api(
        self,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """Проверка через Mobile API (быстрый)"""
        try:
            endpoint = self.API_ENDPOINTS.get(bookmaker, {}).get("mobile")
            if not endpoint:
                return None
            
            # Mobile API часто проще
            async with self.session.get(endpoint) as response:
                if response.status == 200:
                    data = await response.json()
                    balance = data.get('balance', 0)
                    return float(balance) if balance else None
        except Exception as e:
            logger.debug(f"Mobile API check failed for {bookmaker}: {e}")
            return None

    async def _check_via_browser(
        self,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """Проверка через браузер (медленный но надежный)"""
        try:
            # Инициализация браузера если нужен
            if not self.browser:
                self.playwright = await async_playwright().start()
                self.browser = await self.playwright.chromium.launch(
                    headless=True,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-gpu',
                        '--no-sandbox'
                    ]
                )
            
            # Создаем страницу
            page = await self.browser.new_page()
            
            # Быстрая авторизация
            await self._fast_login(page, bookmaker, login, password)
            
            # Быстрый поиск баланса
            balance = await self._fast_find_balance(page, bookmaker)
            
            await page.close()
            
            return balance
            
        except Exception as e:
            logger.error(f"Browser check failed for {bookmaker}: {e}")
            return None

    async def _fast_login(
        self,
        page: Page,
        bookmaker: str,
        login: str,
        password: str
    ):
        """Быстрая авторизация"""
        
        # URL для входа
        urls = {
            "marathon": "https://www.marathonbet.ru/ru/login",
            "fonbet": "https://fonbet.ru",
            "pinnacle": "https://www.pinnacle.com/ru/login"
        }
        
        url = urls.get(bookmaker)
        if not url:
            raise ValueError(f"Нет URL для {bookmaker}")
        
        # Заходим на страницу
        await page.goto(url, wait_until="domcontentloaded")
        
        # Быстрый поиск полей
        login_selectors = [
            "input[name='username']", "input[name='login']",
            "input[type='text']", "#username", "#login",
            "[placeholder*='логин']", "[placeholder*='login']"
        ]
        
        password_selectors = [
            "input[name='password']", "input[type='password']",
            "#password", "#pwd",
            "[placeholder*='пароль']", "[placeholder*='password']"
        ]
        
        # Вводим логин (быстро)
        for selector in login_selectors:
            try:
                login_input = await page.query_selector(selector)
                if login_input:
                    await login_input.fill(login, timeout=2000)
                    break
            except:
                continue
        
        # Вводим пароль (быстро)
        for selector in password_selectors:
            try:
                password_input = await page.query_selector(selector)
                if password_input:
                    await password_input.fill(password, timeout=2000)
                    break
            except:
                continue
        
        # Нажимаем кнопку входа (быстро)
        login_btn_selectors = [
            "button[type='submit']", "button.login",
            ".login-btn", "#login-btn",
            "[type='submit']"
        ]
        
        for selector in login_btn_selectors:
            try:
                login_btn = await page.query_selector(selector)
                if login_btn:
                    await login_btn.click(timeout=2000)
                    break
            except:
                continue
        
        # Ждем загрузки (минимально)
        await page.wait_for_load_state("domcontentloaded", timeout=5000)
        await asyncio.sleep(2)  # Минимальная задержка

    async def _fast_find_balance(
        self,
        page: Page,
        bookmaker: str
    ) -> Optional[float]:
        """Быстрый поиск баланса"""
        
        selectors = self.FAST_SELECTORS.get(bookmaker, [])
        
        # Ищем баланс по селекторам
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
        
        # Если не нашли по селекторам - ищем по тексту
        try:
            # Ищем текст "баланс" на странице
            balance_element = await page.query_selector("text=баланс")
            if balance_element:
                text = await balance_element.text_content()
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
        
        # Паттерны для поиска чисел
        patterns = [
            r'([\d\s,]+)\s*₽',  # Рубли
            r'([\d\s,]+)\s*USD',  # Доллары
            r'([\d\s,]+)\s*EUR',  # Евро
            r'Balance:\s*([\d\s,]+)',  # Balance: XXX
            r'([\d\s,]+)'  # Просто число
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            
            if match:
                number_str = match.group(1).replace(' ', '').replace(',', '.')
                
                try:
                    balance = float(number_str)
                    
                    # Проверка на адекватность
                    if 0 < balance < 1000000:
                        return balance
                        
                except ValueError:
                    continue
        
        return None

    async def check_all_balances_fast(
        self,
        accounts: List[Dict[str, str]]
    ) -> Dict[str, float]:
        """
        Быстрая проверка всех балансов
        
        Args:
            accounts: Список аккаунтов
        
        Returns:
            Словарь {account_id: balance}
        """
        results = {}
        
        # Параллельная проверка (быстрее)
        tasks = []
        for account in accounts:
            bookmaker = account.get('bookmaker', '')
            login = account.get('login', '')
            password = account.get('password', '')
            account_id = account.get('account_id', '')
            
            if all([bookmaker, login, password]):
                task = self.check_balance_fast(bookmaker, login, password)
                tasks.append((account_id, task))
        
        # Выполняем все проверки параллельно
        for account_id, task in tasks:
            try:
                balance = await task
                if balance:
                    results[account_id] = balance
            except Exception as e:
                logger.error(f"Ошибка проверки баланса: {e}")
        
        return results


# Глобальный чекер
fast_balance_checker = FastBalanceChecker()
