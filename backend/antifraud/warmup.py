"""
Human Warmup Module
Прогрев аккаунтов и имитация поведения обычного игрока
"""
import asyncio
import random
from typing import Optional
from datetime import datetime
from loguru import logger
from playwright.async_api import Page


class HumanWarmup:
    """
    Модуль прогрева аккаунтов
    Создает историю поведения, неотличимую от обычного игрока
    """
    
    def __init__(self, page: Page, bookmaker: str):
        self.page = page
        self.bookmaker = bookmaker
        self.session_start = datetime.utcnow()
    
    async def start_session(self):
        """Имитация входа и 'прогулки' по сайту"""
        logger.info(f"🕯️ [WARMUP] Начало прогрева для {self.bookmaker}...")
        
        try:
            # 1. Заходим на главную
            await self.page.goto(self.get_homepage_url(), wait_until="networkidle")
            await asyncio.sleep(random.uniform(2, 4))
            
            # 2. Скроллим страницу (имитация чтения новостей)
            await self.simulate_scroll()
            
            # 3. Рандомно заходим в разделы (не ставки!)
            await self.browse_safe_sections()
            
            # 4. 'Смотрим' топовый матч (наводим мышь на кэфы)
            await self.observe_top_match()
            
            # 5. Делаем паузу (имитация раздумий)
            await self.simulate_pause(duration=(5, 10))
            
            logger.info(f"✅ [WARMUP] Профиль прогрет. Можно приступать к арбитражу.")
            
        except Exception as e:
            logger.error(f"❌ [WARMUP] Ошибка прогрева: {e}")
    
    def get_homepage_url(self) -> str:
        """URL главной страницы БК"""
        urls = {
            "marathon": "https://www.marathonbet.ru",
            "fonbet": "https://fonbet.ru",
            "pinnacle": "https://www.pinnacle.com",
            "olimp": "https://olimp.bet"
        }
        return urls.get(self.bookmaker, "https://www.marathonbet.ru")
    
    async def simulate_scroll(self):
        """Случайные скроллы страницы"""
        logger.debug("[WARMUP] Скроллинг страницы...")
        
        for _ in range(random.randint(2, 5)):
            # Случайная позиция скролла
            y = random.randint(300, 700)
            await self.page.mouse.wheel(0, y)
            
            # Пауза между скроллами (имитация чтения)
            await asyncio.sleep(random.uniform(1.5, 3.5))
        
        # Возврат наверх
        await self.page.mouse.wheel(0, -1000)
        await asyncio.sleep(0.5)
    
    async def browse_safe_sections(self):
        """Просмотр безопасных разделов"""
        logger.debug("[WARMUP] Просмотр разделов...")
        
        sections = ["results", "statistics", "news", "promotions"]
        
        # Выбираем 1-2 раздела для посещения
        to_visit = random.sample(sections, random.randint(1, 2))
        
        for section in to_visit:
            try:
                # Ищем ссылку на раздел
                link = await self.page.query_selector(f"text={section}")
                if link:
                    await link.click()
                    await asyncio.sleep(random.uniform(3, 7))
                    
                    # Скроллим в разделе
                    await self.simulate_scroll()
                    
                    # Возврат на главную
                    await self.page.goto(self.get_homepage_url(), wait_until="networkidle")
                    await asyncio.sleep(1)
            except Exception as e:
                logger.debug(f"Не удалось посетить раздел {section}: {e}")
    
    async def observe_top_match(self):
        """Наблюдение за топовым матчем (имитация выбора ставки)"""
        logger.debug("[WARMUP] Наблюдение за матчем...")
        
        try:
            # Находим топ-матч (обычно первый в списке)
            top_match = await self.page.query_selector("[class*='match'], [class*='event']")
            
            if top_match:
                await top_match.scroll_into_view_if_needed()
                await asyncio.sleep(1)
                
                # Наводим мышь на коэффициенты
                odds_cells = await self.page.query_selector_all(".odds-cell, .coef, [class*='odds']")
                if odds_cells:
                    for cell in odds_cells[:3]:  # Первые 3 кэфа
                        await cell.hover()
                        await asyncio.sleep(random.uniform(0.5, 1.5))
                
                # Пауза (имитация раздумий)
                await self.simulate_pause(duration=(3, 6))
        except Exception as e:
            logger.debug(f"Ошибка наблюдения за матчем: {e}")
    
    async def simulate_pause(self, duration: tuple = (2, 5)):
        """Пауза с активностью на странице"""
        logger.debug(f"[WARMUP] Пауза на {duration} секунд...")
        
        pause_time = random.uniform(*duration)
        await asyncio.sleep(pause_time)
    
    async def end_session(self):
        """Корректное завершение сессии"""
        logger.info(f"🔚 [WARMUP] Завершение сессии прогрева")
        
        # Делаем вид что уходим
        await self.page.goto(self.get_homepage_url())
        await asyncio.sleep(2)


class BehaviorMimicry:
    """
    Модуль имитации поведения игрока
    Используется ВО ВРЕМЯ размещения ставок
    """
    
    def __init__(self, page: Page):
        self.page = page
        self.action_history = []
    
    async def mimic_research(self):
        """Имитация исследования перед ставкой"""
        logger.debug("[MIMICRY] Исследование линии...")
        
        actions = [
            self.research_match_stats,
            self.compare_odds,
            self.check_team_form,
            self.random_navigation
        ]
        
        # Выполняем 2-3 действия перед ставкой
        to_do = random.sample(actions, random.randint(2, 3))
        
        for action in to_do:
            await action()
            await asyncio.sleep(random.uniform(1, 3))
    
    async def research_match_stats(self):
        """Просмотр статистики матча"""
        try:
            # Ищем вкладку статистики
            stats_tab = await self.page.query_selector("text=Stats")
            if stats_tab:
                await stats_tab.click()
                await asyncio.sleep(random.uniform(3, 7))
        except Exception:
            pass
    
    async def compare_odds(self):
        """Сравнение коэффициентов (имитация)"""
        try:
            # Наводим мышь на разные коэффициенты
            odds = await self.page.query_selector_all(".odds, .coef")
            
            if odds:
                for _ in range(random.randint(3, 5)):
                    odd = random.choice(odds)
                    await odd.hover()
                    await asyncio.sleep(random.uniform(0.8, 2.0))
        except Exception:
            pass
    
    async def check_team_form(self):
        """Проверка формы команд"""
        try:
            # Ищем информацию о командах
            team_info = await self.page.query_selector("[class*='team'], [class*='club']")
            if team_info:
                await team_info.scroll_into_view_if_needed()
                await asyncio.sleep(random.uniform(2, 5))
        except Exception:
            pass
    
    async def random_navigation(self):
        """Случайная навигация"""
        try:
            # Скроллим страницу
            await self.page.mouse.wheel(0, random.randint(200, 500))
            await asyncio.sleep(1)
            await self.page.mouse.wheel(0, -random.randint(100, 300))
            await asyncio.sleep(0.5)
        except Exception:
            pass
    
    async def mimic_bet_placement(self, stake: float):
        """Имитация размещения ставки"""
        logger.debug(f"[MIMICRY] Имитация ставки {stake}...")
        
        # 1. Пауза перед вводом суммы
        await asyncio.sleep(random.uniform(1.5, 3.0))
        
        # 2. Ввод суммы с задержками (человеческий ввод)
        stake_input = await self.page.query_selector("input[class*='stake'], input[class*='bet']")
        if stake_input:
            stake_str = str(int(stake))
            for char in stake_str:
                await stake_input.type(char)
                await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # 3. Пауза перед подтверждением (раздумья)
        await asyncio.sleep(random.uniform(2.0, 4.0))
        
        # 4. Проверка купона еще раз
        await self.check_bet_slip()
        
        # 5. Финальная пауза
        await asyncio.sleep(random.uniform(1.0, 2.0))
    
    async def check_bet_slip(self):
        """Проверка купона перед ставкой"""
        try:
            bet_slip = await self.page.query_selector("[class*='bet-slip'], [class*='coupon']")
            if bet_slip:
                await bet_slip.hover()
                await asyncio.sleep(1)
        except Exception:
            pass


class SessionManager:
    """Менеджер сессий прогрева"""
    
    def __init__(self):
        self.sessions = {}
        self.warmup_required = True
        self.warmup_duration = 5  # минут
    
    def should_warmup(self, account_id: str) -> bool:
        """Проверка необходимости прогрева"""
        last_session = self.sessions.get(account_id)
        
        if not last_session:
            return True
        
        # Если прошло больше 2 часов с последней сессии
        from datetime import timedelta
        if datetime.utcnow() - last_session > timedelta(hours=2):
            return True
        
        return False
    
    def record_session(self, account_id: str):
        """Запись сессии"""
        self.sessions[account_id] = datetime.utcnow()
    
    async def warmup_account(self, page: Page, bookmaker: str, account_id: str):
        """Прогрев аккаунта"""
        if self.should_warmup(account_id):
            warmup = HumanWarmup(page, bookmaker)
            await warmup.start_session()
            self.record_session(account_id)
        else:
            logger.debug(f"[SESSION] Аккаунт {account_id} уже прогрет")


# Глобальный менеджер
session_manager = SessionManager()
