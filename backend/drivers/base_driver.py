"""
GHOST IMPERIUM - Base Driver
Базовый класс для всех драйверов букмекеров
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from datetime import datetime
from loguru import logger

try:
    from playwright.async_api import async_playwright, Browser, Page, BrowserContext
    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False
    logger.warning("Playwright не установлен. Драйверы работать не будут.")


class BaseDriver(ABC):
    """
    Базовый класс драйвера букмекера
    Все драйверы наследуются от этого класса
    """
    
    def __init__(self, bookmaker: str, headless: bool = True):
        """
        Инициализация драйвера
        
        Args:
            bookmaker: Название букмекера
            headless: Запуск в headless режиме
        """
        self.bookmaker = bookmaker
        self.headless = headless
        
        # Playwright объекты
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
        # Состояние
        self.is_initialized = False
        self.is_logged_in = False
        self.last_activity = datetime.utcnow()
        
        # Конфигурация
        self.config = {
            "viewport": {"width": 1920, "height": 1080},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "timeout": 30000,
            "navigation_timeout": 60000
        }
    
    async def initialize(self):
        """Инициализация браузера"""
        if not HAS_PLAYWRIGHT:
            raise ImportError("Playwright не установлен. Установите: pip install playwright")
        
        try:
            logger.info(f"🌐 Инициализация драйвера {self.bookmaker}...")
            
            # Запуск Playwright
            self.playwright = await async_playwright().start()
            
            # Запуск браузера
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--disable-dev-shm-usage",
                    "--no-sandbox"
                ]
            )
            
            # Создание контекста
            self.context = await self.browser.new_context(
                viewport=self.config["viewport"],
                user_agent=self.config["user_agent"],
                ignore_https_errors=True,
                java_script_enabled=True
            )
            
            # Создание страницы
            self.page = await self.context.new_page()
            
            # Настройка таймаутов
            self.page.set_default_timeout(self.config["timeout"])
            self.page.set_default_navigation_timeout(self.config["navigation_timeout"])
            
            self.is_initialized = True
            logger.info(f"✅ Драйвер {self.bookmaker} инициализирован")
            
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации драйвера {self.bookmaker}: {e}")
            raise
    
    async def close(self):
        """Закрытие браузера"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            
            self.is_initialized = False
            self.is_logged_in = False
            
            logger.info(f"🛑 Драйвер {self.bookmaker} закрыт")
            
        except Exception as e:
            logger.error(f"❌ Ошибка закрытия драйвера {self.bookmaker}: {e}")
    
    @abstractmethod
    async def login(self, credentials: Dict[str, str] = None) -> bool:
        """
        Авторизация в букмекере
        
        Args:
            credentials: Учетные данные {"login": "...", "password": "..."}
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def navigate_to_event(self, event_id: str, sport: str = "football") -> bool:
        """
        Переход на страницу события
        
        Args:
            event_id: ID события
            sport: Вид спорта
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def select_market(self, market: str) -> bool:
        """
        Выбор рынка (1X2, Total, Handicap)
        
        Args:
            market: Название рынка
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def select_outcome(self, selection: str, handicap: float = None) -> bool:
        """
        Выбор исхода
        
        Args:
            selection: Исход (1, X, 2, Over, Under)
            handicap: Фора или тотал
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def enter_stake(self, amount: float) -> bool:
        """
        Ввод суммы ставки
        
        Args:
            amount: Сумма ставки
        
        Returns:
            True если успешно
        """
        pass
    
    @abstractmethod
    async def confirm_bet(self) -> Optional[str]:
        """
        Подтверждение ставки
        
        Returns:
            ID ставки или None
        """
        pass
    
    @abstractmethod
    async def check_bet_result(self, bet_id: str) -> Optional[str]:
        """
        Проверка результата ставки
        
        Args:
            bet_id: ID ставки
        
        Returns:
            "won", "lost", "pending" или None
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
    
    async def screenshot(self, name: str = None) -> str:
        """
        Делает скриншот текущей страницы
        
        Args:
            name: Имя файла
        
        Returns:
            Путь к файлу
        """
        if not self.page:
            return ""
        
        filename = name or f"{self.bookmaker}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = f"data/debug/{filename}"
        
        try:
            await self.page.screenshot(path=filepath, full_page=False)
            logger.debug(f"📸 Скриншот сохранен: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"❌ Ошибка скриншота: {e}")
            return ""
    
    async def wait_for_element(self, selector: str, timeout: int = None) -> bool:
        """
        Ожидание элемента на странице
        
        Args:
            selector: CSS селектор
            timeout: Таймаут в миллисекундах
        
        Returns:
            True если элемент найден
        """
        if not self.page:
            return False
        
        try:
            await self.page.wait_for_selector(
                selector,
                timeout=timeout or self.config["timeout"]
            )
            return True
        except Exception:
            return False
    
    async def click_element(self, selector: str) -> bool:
        """
        Клик по элементу
        
        Args:
            selector: CSS селектор
        
        Returns:
            True если успешно
        """
        if not self.page:
            return False
        
        try:
            await self.page.click(selector, timeout=self.config["timeout"])
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка клика по {selector}: {e}")
            return False
    
    async def fill_input(self, selector: str, value: str) -> bool:
        """
        Заполнение поля ввода
        
        Args:
            selector: CSS селектор
            value: Значение
        
        Returns:
            True если успешно
        """
        if not self.page:
            return False
        
        try:
            await self.page.fill(selector, value, timeout=self.config["timeout"])
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка заполнения {selector}: {e}")
            return False
    
    async def get_text(self, selector: str) -> Optional[str]:
        """
        Получение текста элемента
        
        Args:
            selector: CSS селектор
        
        Returns:
            Текст или None
        """
        if not self.page:
            return None
        
        try:
            element = await self.page.wait_for_selector(
                selector,
                timeout=self.config["timeout"]
            )
            if element:
                return await element.text_content()
            return None
        except Exception:
            return None
    
    async def random_delay(self, min_seconds: float = 0.5, max_seconds: float = 2.0):
        """Случайная задержка для имитации человеческого поведения"""
        import random
        import asyncio
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)
    
    def update_activity(self):
        """Обновление времени последней активности"""
        self.last_activity = datetime.utcnow()