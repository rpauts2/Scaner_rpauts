"""
Base Driver Interface
Базовый интерфейс для всех драйверов БК
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from playwright.async_api import Page, BrowserContext
from loguru import logger


class BaseBookmakerDriver(ABC):
    """Базовый класс для всех драйверов букмекеров"""
    
    # Название БК
    BOOKMAKER_NAME: str = "base"
    
    # Селекторы (переопределяются в наследниках)
    SELECTORS: Dict[str, str] = {
        "login_url": "",
        "home_url": "",
        "balance_url": "",
        "login_button": "",
        "username_field": "",
        "password_field": "",
        "submit_button": "",
        "balance_element": "",
        "bet_input": "",
        "max_stake_element": ""
    }
    
    # Настройки
    NEEDS_SMS: bool = False
    NEEDS_CAPTCHA: bool = False
    NEEDS_2FA: bool = False
    BALANCE_NEEDS_CLICK: bool = False
    
    def __init__(self, page: Page, context: BrowserContext):
        self.page = page
        self.context = context
        logger.info(f"🚀 {self.BOOKMAKER_NAME} драйвер инициализирован")
    
    @abstractmethod
    async def login(self, username: str, password: str) -> bool:
        """
        Вход в аккаунт
        
        Args:
            username: Логин
            password: Пароль
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def get_balance(self) -> Optional[float]:
        """
        Получение баланса
        
        Returns:
            Баланс или None
        """
        pass
    
    async def get_max_stake(self) -> Optional[float]:
        """
        Проверка максимального лимита ставки
        
        Returns:
            Максимальная ставка или None
        """
        try:
            element = await self.page.query_selector(self.SELECTORS.get("max_stake_element", ""))
            if element:
                text = await element.text_content()
                return self._parse_number(text)
            return None
        except:
            return None
    
    async def place_bet(self, amount: float) -> bool:
        """
        Размещение ставки
        
        Args:
            amount: Сумма ставки
        
        Returns:
            True если успешно
        """
        try:
            # Ввод суммы
            bet_input = await self.page.query_selector(self.SELECTORS.get("bet_input", ""))
            if bet_input:
                await bet_input.fill(str(amount))
                await asyncio.sleep(1)
                
                # Клик подтвердить
                confirm_btn = await self.page.query_selector("button:has-text('Поставить'), button:has-text('Place Bet')")
                if confirm_btn:
                    await confirm_btn.click()
                    return True
            
            return False
        except Exception as e:
            logger.error(f"❌ Ошибка размещения ставки: {e}")
            return False
    
    def _parse_number(self, text: str) -> Optional[float]:
        """Парсинг числа из текста"""
        import re
        if not text:
            return None
        
        # Удаляем пробелы и запятые
        text = text.replace(' ', '').replace(',', '.')
        
        # Ищем число
        match = re.search(r'[\d.]+', text)
        if match:
            try:
                return float(match.group())
            except:
                return None
        
        return None
    
    async def smart_find_element(self, keywords: List[str], element_type: str = "button") -> Optional:
        """
        Умный поиск элемента по ключевым словам
        
        Args:
            keywords: Ключевые слова (например, ["Войти", "Login"])
            element_type: Тип элемента (button, input, div, etc.)
        
        Returns:
            Элемент или None
        """
        try:
            # Ищем через JavaScript
            result = await self.page.evaluate(f'''
                () => {{
                    const elements = document.querySelectorAll('{element_type}, a, div, span');
                    const keywords = {keywords};
                    
                    for (let el of elements) {{
                        const text = el.textContent.toLowerCase();
                        for (let keyword of keywords) {{
                            if (text.includes(keyword.toLowerCase())) {{
                                return {{
                                    found: true,
                                    selector: el.tagName.toLowerCase() + '.' + el.className.split(' ')[0]
                                }};
                            }}
                        }}
                    }}
                    return {{ found: false }};
                }}
            ''')
            
            if result.get('found'):
                selector = result.get('selector')
                return await self.page.query_selector(selector)
            
            return None
            
        except Exception as e:
            logger.debug(f"Умный поиск не сработал: {e}")
            return None
    
    async def auto_detect_selectors(self) -> Dict[str, str]:
        """
        Автоматическое определение селекторов
        
        Returns:
            Словарь с селекторами
        """
        detected = {}
        
        # Поиск кнопки входа
        login_btn = await self.smart_find_element(["Войти", "Login", "Вход", "Enter"])
        if login_btn:
            detected["login_button"] = "auto-detected"
        
        # Поиск поля логина
        login_field = await self.smart_find_element(["Логин", "Login", "Username"], "input")
        if login_field:
            detected["username_field"] = "auto-detected"
        
        # Поиск поля пароля
        pass_field = await self.page.query_selector("input[type='password']")
        if pass_field:
            detected["password_field"] = "input[type='password']"
        
        return detected


# Глобальный реестр драйверов
DRIVER_REGISTRY: Dict[str, type] = {}


def register_driver(bookmaker_name: str):
    """Декоратор для регистрации драйвера"""
    def decorator(cls):
        cls.BOOKMAKER_NAME = bookmaker_name
        DRIVER_REGISTRY[bookmaker_name.lower()] = cls
        return cls
    return decorator


def get_driver(bookmaker_name: str, page: Page, context: BrowserContext) -> Optional[BaseBookmakerDriver]:
    """Получение драйвера для БК"""
    driver_class = DRIVER_REGISTRY.get(bookmaker_name.lower())
    
    if driver_class:
        return driver_class(page, context)
    else:
        logger.warning(f"⚠️ Драйвер для {bookmaker_name} не найден, используем базовый")
        return BaseBookmakerDriver(page, context)
