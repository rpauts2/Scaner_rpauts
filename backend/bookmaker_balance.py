"""
Bookmaker Balance Checker
Проверка реального баланса на сайтах БК
"""
import asyncio
from typing import Dict, List, Optional
from loguru import logger
from playwright.async_api import async_playwright, Page


class BookmakerBalanceChecker:
    """Проверка баланса в БК"""

    # Селекторы для разных БК
    BALANCE_SELECTORS = {
        "marathon": [
            ".balance", ".account-balance", "[class*='balance']",
            "[data-testid='balance']", "#balance"
        ],
        "fonbet": [
            ".balance", ".account-balance", "[class*='balance']",
            ".header-balance"
        ],
        "pinnacle": [
            ".balance", ".account-balance", "[class*='balance']",
            "#balance"
        ],
        "olimp": [
            ".balance", ".account-balance", "[class*='balance']",
            ".header-balance"
        ],
        "1xbet": [
            ".balance", ".account-balance", "[class*='balance']",
            ".header-balance"
        ]
    }

    def __init__(self):
        self.playwright = None
        self.browser = None

    async def initialize(self):
        """Инициализация Playwright"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=['--disable-blink-features=AutomationControlled']
        )

    async def close(self):
        """Закрытие"""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()

    async def check_balance(
        self,
        bookmaker: str,
        login: str,
        password: str
    ) -> Optional[float]:
        """
        Проверка баланса в БК
        
        Args:
            bookmaker: Название БК
            login: Логин
            password: Пароль
        
        Returns:
            Баланс или None
        """
        try:
            # Получаем селекторы для БК
            selectors = self.BALANCE_SELECTORS.get(bookmaker, [])
            if not selectors:
                logger.warning(f"❌ Нет селекторов для {bookmaker}")
                return None

            # Создаем страницу
            page = await self.browser.new_page()
            
            # Заходим на сайт
            await self._login_to_bookmaker(page, bookmaker, login, password)
            
            # Ждем загрузки
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(3)

            # Ищем баланс
            balance = await self._find_balance(page, selectors)
            
            await page.close()
            
            if balance:
                logger.info(f"✅ Баланс {bookmaker}: {balance}₽")
            
            return balance
            
        except Exception as e:
            logger.error(f"❌ Ошибка проверки баланса {bookmaker}: {e}")
            return None

    async def _login_to_bookmaker(
        self,
        page: Page,
        bookmaker: str,
        login: str,
        password: str
    ):
        """Вход в аккаунт БК"""
        
        # URL для входа
        urls = {
            "marathon": "https://www.marathonbet.ru/ru/login",
            "fonbet": "https://fonbet.ru",
            "pinnacle": "https://www.pinnacle.com/ru/login",
            "olimp": "https://olimp.bet/login",
            "1xbet": "https://1xbet.ru/login"
        }
        
        url = urls.get(bookmaker)
        if not url:
            raise ValueError(f"Нет URL для {bookmaker}")
        
        # Заходим на страницу входа
        await page.goto(url, wait_until="networkidle")
        
        # Ищем поля ввода
        login_selectors = [
            "input[name='username']", "input[name='login']",
            "input[type='text']", "#username", "#login"
        ]
        
        password_selectors = [
            "input[name='password']", "input[type='password']",
            "#password", "#pwd"
        ]
        
        login_btn_selectors = [
            "button[type='submit']", "button.login",
            ".login-btn", "#login-btn"
        ]
        
        # Вводим логин
        for selector in login_selectors:
            try:
                login_input = await page.query_selector(selector)
                if login_input:
                    await login_input.fill(login)
                    break
            except:
                continue
        
        # Вводим пароль
        for selector in password_selectors:
            try:
                password_input = await page.query_selector(selector)
                if password_input:
                    await password_input.fill(password)
                    break
            except:
                continue
        
        # Нажимаем кнопку входа
        for selector in login_btn_selectors:
            try:
                login_btn = await page.query_selector(selector)
                if login_btn:
                    await login_btn.click()
                    break
            except:
                continue
        
        # Ждем загрузки
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(3)

    async def _find_balance(
        self,
        page: Page,
        selectors: List[str]
    ) -> Optional[float]:
        """Поиск баланса на странице"""
        
        for selector in selectors:
            try:
                elements = await page.query_selector_all(selector)
                
                for element in elements:
                    text = await element.text_content()
                    
                    # Извлекаем число из текста
                    balance = self._parse_balance(text)
                    
                    if balance and balance > 0:
                        return balance
                        
            except Exception as e:
                logger.debug(f"Не удалось найти баланс по селектору {selector}: {e}")
                continue
        
        return None

    def _parse_balance(self, text: str) -> Optional[float]:
        """Парсинг баланса из текста"""
        import re
        
        # Удаляем лишние символы
        text = text.strip()
        
        # Ищем числа с валютой
        patterns = [
            r'([\d\s,]+)\s*₽',  # Рубли
            r'([\d\s,]+)\s*USD',  # Доллары
            r'([\d\s,]+)\s*EUR',  # Евро
            r'([\d\s,]+)\s*KZT',  # Тенге
            r'Balance:\s*([\d\s,]+)',  # Balance: XXX
            r'^([\d\s,]+)$'  # Просто число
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

    async def check_all_balances(
        self,
        accounts: List[Dict[str, str]]
    ) -> Dict[str, float]:
        """
        Проверка всех балансов
        
        Args:
            accounts: Список аккаунтов
        
        Returns:
            Словарь {account_id: balance}
        """
        results = {}
        
        for account in accounts:
            bookmaker = account.get('bookmaker', '')
            login = account.get('login', '')
            password = account.get('password', '')
            account_id = account.get('account_id', '')
            
            if not all([bookmaker, login, password]):
                continue
            
            balance = await self.check_balance(bookmaker, login, password)
            
            if balance:
                results[account_id] = balance
        
        return results


# Глобальный чекер
balance_checker = BookmakerBalanceChecker()
