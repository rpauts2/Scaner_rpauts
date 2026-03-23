"""
Модуль автоматической простановки ставок
Управление браузером через Playwright с Human-Like поведением
"""
import asyncio
import random
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from loguru import logger
from playwright.async_api import async_playwright, Browser, BrowserContext, Page

# Импорт антидетект модулей
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "backend"))
from antidetect import AntiDetectManager, FingerprintProfile
from proxy import ProxyManager, ProxyProfile, ProxyConfig


@dataclass
class BetConfig:
    """Конфигурация ставки"""
    bookmaker: str
    event_id: str
    market: str
    selection: str
    odds: float
    stake: float
    handicap: Optional[float] = None


@dataclass
class AccountConfig:
    """Конфигурация аккаунта БК"""
    bookmaker: str
    username: str
    password: str
    proxy_id: Optional[str] = None
    fingerprint_id: Optional[str] = None


class HumanBehaviorSimulator:
    """Симулятор человеческого поведения"""
    
    @staticmethod
    async def human_pause(multiplier: float = 1.0):
        """Человеческая пауза перед действием"""
        delay = random.uniform(1.5, 3.0) * multiplier
        await asyncio.sleep(delay)
    
    @staticmethod
    async def random_scroll(page: Page, min_lines: int = 1, max_lines: int = 5):
        """Случайный скролл страницы"""
        lines = random.randint(min_lines, max_lines)
        await page.mouse.wheel(0, lines * 100)
        await asyncio.sleep(random.uniform(0.2, 0.5))
    
    @staticmethod
    async def warm_up(page: Page, duration_seconds: int = 10):
        """Warm-up: «прогулка» по сайту перед ставкой"""
        logger.debug("Начало warm-up...")
        
        start_time = datetime.utcnow()
        actions = 0
        
        while (datetime.utcnow() - start_time).total_seconds() < duration_seconds:
            action = random.choice(["scroll", "hover", "pause"])
            
            if action == "scroll":
                await HumanBehaviorSimulator.random_scroll(page)
                actions += 1
            elif action == "hover":
                x = random.randint(100, 800)
                y = random.randint(100, 600)
                await page.mouse.move(x, y)
                await asyncio.sleep(0.5)
                actions += 1
            elif action == "pause":
                await HumanBehaviorSimulator.human_pause(0.3)
        
        logger.debug(f"Warm-up завершен: {actions} действий")
    
    @staticmethod
    async def human_mouse_move(page: Page, target_x: int, target_y: int, duration: float = 1.0):
        """Движение мыши по кривой Безье"""
        start_x, start_y = 0, 0
        control_x = start_x + (target_x - start_x) * 0.5 + random.randint(-100, 100)
        control_y = start_y + (target_y - start_y) * 0.5 + random.randint(-100, 100)
        
        steps = int(duration * 60)
        for i in range(steps):
            t = i / steps
            x = int((1 - t) ** 2 * start_x + 2 * (1 - t) * t * control_x + t ** 2 * target_x)
            y = int((1 - t) ** 2 * start_y + 2 * (1 - t) * t * control_y + t ** 2 * target_y)
            await page.mouse.move(x, y)
            await asyncio.sleep(duration / steps)
        
        await page.mouse.move(target_x, target_y)
    
    @staticmethod
    async def human_click(page: Page, selector: str):
        """Человеческий клик с задержкой и движением"""
        await HumanBehaviorSimulator.human_pause(0.5)
        
        element = await page.query_selector(selector)
        if not element:
            raise ValueError(f"Элемент {selector} не найден")
        
        box = await element.bounding_box()
        if not box:
            raise ValueError(f"Не удалось получить координаты {selector}")
        
        target_x = int(box["x"] + box["width"] / 2 + random.randint(-10, 10))
        target_y = int(box["y"] + box["height"] / 2 + random.randint(-10, 10))
        
        await HumanBehaviorSimulator.human_mouse_move(page, target_x, target_y, duration=0.8)
        await asyncio.sleep(random.uniform(0.1, 0.3))
        await page.click(selector)
        await asyncio.sleep(random.uniform(0.2, 0.5))
    
    @staticmethod
    async def human_type(page: Page, selector: str, text: str):
        """Человеческий ввод текста с рандомизированными задержками"""
        await HumanBehaviorSimulator.human_click(page, selector)
        
        for char in text:
            await page.keyboard.type(char)
            await asyncio.sleep(random.uniform(0.05, 0.2))
            
            # Иногда люди делают паузы посередине ввода
            if random.random() < 0.1:
                await asyncio.sleep(random.uniform(0.3, 0.8))
        
        await HumanBehaviorSimulator.human_pause(0.3)


class BettingBot:
    """Бот для автоматической простановки ставок с Human-Like поведением"""

    BOOKMAKER_SELECTORS = {
        "marathon": {
            "login_url": "https://www.marathonbet.ru/ru/login",
            "username_input": "input[name='username']",
            "password_input": "input[name='password']",
            "login_btn": "button[type='submit']",
            "bet_slip": ".betslip",
            "stake_input": ".stake-input",
            "place_bet_btn": ".place-bet-btn"
        },
        "fonbet": {
            "login_url": "https://fonbet.ru",
            "username_input": "input[name='login']",
            "password_input": "input[name='password']",
            "login_btn": "button[type='submit']",
            "bet_slip": ".bet-slip",
            "stake_input": ".input-stake",
            "place_bet_btn": ".btn-confirm"
        }
    }

    def __init__(
        self,
        anti_detect: bool = True,
        mouse_simulation: bool = True,
        warm_up_enabled: bool = True,
        headless: bool = False
    ):
        self.anti_detect = anti_detect
        self.mouse_simulation = mouse_simulation
        self.warm_up_enabled = warm_up_enabled
        self.headless = headless
        
        self.fingerprint_manager = AntiDetectManager() if anti_detect else None
        self.proxy_manager = ProxyManager()
        
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self._playwright = None
        
        self.accounts: Dict[str, AccountConfig] = {}
        self.bets_placed = 0
        self.bets_failed = 0
        self.last_bet_time: Optional[datetime] = None

    async def __aenter__(self):
        await self.initialize()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def initialize(self):
        """Инициализация браузера с антидетектом"""
        self._playwright = await async_playwright().start()

        browser_args = {
            "headless": self.headless,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process"
            ]
        }

        self.browser = await self._playwright.chromium.launch(**browser_args)
        
        # Создание профиля антидетекта
        if self.anti_detect and self.fingerprint_manager:
            profile_id = f"session_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            profile = self.fingerprint_manager.create_profile(
                profile_id, 
                country="RU", 
                city="Moscow"
            )
            
            self.context = await self.browser.new_context(
                viewport={"width": profile.screen_width, "height": profile.screen_height},
                user_agent=profile.user_agent,
                locale=profile.languages[0],
                timezone_id=profile.timezone,
                permissions=["geolocation"],
                geolocation={
                    "latitude": profile.latitude,
                    "longitude": profile.longitude,
                    "accuracy": profile.geolocation_accuracy
                }
            )
        else:
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080}
            )

        self.page = await self.context.new_pages()[0]

        # Применение stealth
        if self.anti_detect and self.fingerprint_manager:
            await self.fingerprint_manager.apply_profile_to_page(profile_id, self.page)

        logger.info("Браузер инициализирован с антидетектом")

    async def close(self):
        """Закрытие браузера"""
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Браузер закрыт")

    def add_account(self, account_id: str, config: AccountConfig):
        """Добавление аккаунта"""
        self.accounts[account_id] = config
        logger.info(f"Добавлен аккаунт {account_id} ({config.bookmaker})")

    async def login(self, account_id: str) -> bool:
        """
        Вход в аккаунт БК с human-like поведением
        
        Args:
            account_id: ID аккаунта
        
        Returns:
            True если успешно
        """
        account = self.accounts.get(account_id)
        if not account:
            logger.error(f"Аккаунт {account_id} не найден")
            return False
        
        selectors = self.BOOKMAKER_SELECTORS.get(account.bookmaker)
        if not selectors:
            logger.error(f"Селекторы для {account.bookmaker} не найдены")
            return False
        
        try:
            # Переход на страницу входа
            await self.page.goto(selectors["login_url"])
            await HumanBehaviorSimulator.human_pause(1.0)
            
            # Warm-up перед вводом данных
            if self.warm_up_enabled:
                await HumanBehaviorSimulator.warm_up(self.page, duration_seconds=5)
            
            # Ввод данных с human-like задержками
            if self.mouse_simulation:
                await HumanBehaviorSimulator.human_type(
                    self.page, 
                    selectors["username_input"], 
                    account.username
                )
                await HumanBehaviorSimulator.human_type(
                    self.page, 
                    selectors["password_input"], 
                    account.password
                )
            else:
                await self.page.fill(selectors["username_input"], account.username)
                await self.page.fill(selectors["password_input"], account.password)
                await asyncio.sleep(random.uniform(0.5, 1.0))
            
            # Клик по кнопке входа
            await HumanBehaviorSimulator.human_click(self.page, selectors["login_btn"])
            await self.page.wait_for_load_state("networkidle")
            
            # Пауза после входа (имитация «осмотра»)
            await HumanBehaviorSimulator.human_pause(2.0)
            
            logger.info(f"Вход в {account.bookmaker} выполнен ({account_id})")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка входа в {account.bookmaker}: {e}")
            return False

    async def place_bet(self, config: BetConfig, account_id: Optional[str] = None) -> bool:
        """
        Размещение ставки с human-like поведением
        
        Args:
            config: Конфигурация ставки
            account_id: ID аккаунта (опционально)
        
        Returns:
            True если успешно
        """
        start_time = datetime.utcnow()
        
        # Проверка лимитов
        if self.last_bet_time:
            time_since_last = (start_time - self.last_bet_time).total_seconds()
            if time_since_last < 60:  # Минимум 1 минута между ставками
                logger.warning(f"Слишком быстро после последней ставки: {time_since_last:.1f}s")
                await asyncio.sleep(60 - time_since_last)
        
        try:
            selectors = self.BOOKMAKER_SELECTORS.get(config.bookmaker)
            if not selectors:
                logger.error(f"Селекторы для {config.bookmaker} не найдены")
                self.bets_failed += 1
                return False

            # Warm-up перед ставкой
            if self.warm_up_enabled:
                await HumanBehaviorSimulator.warm_up(self.page, duration_seconds=8)

            # Переход к событию
            await self._navigate_to_event(config.event_id, config.bookmaker)
            await HumanBehaviorSimulator.human_pause(1.5)

            # Выбор рынка и исхода
            await self._select_market(config.market, config.selection, config.handicap)
            await HumanBehaviorSimulator.human_pause(2.0)  # «Обдумывание» перед ставкой

            # Ввод суммы ставки
            await self._enter_stake(config.stake)
            await HumanBehaviorSimulator.human_pause(1.5)

            # Подтверждение (с финальной паузой)
            await HumanBehaviorSimulator.human_pause(1.0)
            await self._confirm_bet()

            # Успех
            self.bets_placed += 1
            self.last_bet_time = start_time
            
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            logger.info(f"✅ Ставка размещена: {config.selection} @ {config.odds} ({elapsed:.1f}s)")
            return True

        except Exception as e:
            self.bets_failed += 1
            logger.error(f"❌ Ошибка при размещении ставки: {e}")
            return False

    async def _navigate_to_event(self, event_id: str, bookmaker: str):
        """Навигация к событию"""
        # Реализация зависит от структуры сайта БК
        # Здесь должна быть логика поиска события в линии
        await asyncio.sleep(random.uniform(1.0, 2.0))

    async def _select_market(self, market: str, selection: str, handicap: Optional[float]):
        """Выбор рынка и исхода"""
        # Поиск нужного коэффициента на странице
        odds_selector = f"button[data-odds='{selection}']"
        await HumanBehaviorSimulator.human_click(self.page, odds_selector)
        await asyncio.sleep(random.uniform(0.5, 1.0))

    async def _enter_stake(self, stake: float):
        """Ввод суммы ставки"""
        stake_input = "input.bet-stake"
        await HumanBehaviorSimulator.human_type(self.page, stake_input, str(stake))

    async def _confirm_bet(self):
        """Подтверждение ставки"""
        confirm_btn = "button.confirm-bet"
        await HumanBehaviorSimulator.human_click(self.page, confirm_btn)
        await self.page.wait_for_load_state("networkidle")

    def get_stats(self) -> Dict[str, Any]:
        """Статистика бота"""
        return {
            "bets_placed": self.bets_placed,
            "bets_failed": self.bets_failed,
            "success_rate": self.bets_placed / (self.bets_placed + self.bets_failed) 
                if (self.bets_placed + self.bets_failed) > 0 else 0,
            "last_bet": self.last_bet_time.isoformat() if self.last_bet_time else None
        }
