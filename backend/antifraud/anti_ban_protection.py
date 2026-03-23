"""
Anti-Ban Protection Module
Комплексная защита от бана аккаунта
Имитация поведения реального "лудика" (лудомана)
"""
import asyncio
import random
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger


class LudikMood(Enum):
    """Настроение "лудика" """
    CALM = "calm"  # Спокойный, ставит аккуратно
    AZART = "azart"  # Азартный, повышает ставки
    TILT = "tilt"  # После проигрыша, хочет отыграться
    CAREFUL = "careful"  # Осторожный после выигрыша
    RANDOM = "random"  # Случайное настроение


class BanRiskLevel(Enum):
    """Уровень риска бана"""
    LOW = "low"  # 0-20%
    MEDIUM = "medium"  # 20-50%
    HIGH = "high"  # 50-80%
    CRITICAL = "critical"  # 80-100%


@dataclass
class LudikProfile:
    """
    Профиль "реального лудика"
    Каждый аккаунт имеет уникальный профиль
    """
    account_id: str
    bookmaker: str
    
    # Личные данные
    age_range: str  # "18-25", "26-35", "36-50", "50+"
    experience_level: str  # "newbie", "regular", "experienced"
    
    # Паттерны поведения
    preferred_sports: List[str]
    preferred_markets: List[str]
    preferred_bet_types: List[str]
    
    # Финансы
    avg_stake_percent: float  # % от банка на ставку
    max_stake_percent: float
    min_stake_percent: float
    
    # Время
    active_hours: Dict[str, Tuple[int, int]]  # {"weekday": (18, 23)}
    avg_session_duration: int  # минут
    bets_per_session: int
    
    # Эмоции
    tilt_probability: float  # Шанс "тильта" после проигрыша
    chase_losses: bool  # Отыгрывается ли после проигрыша
    increase_after_win: bool  # Повышает ли после выигрыша
    
    # Уникальные особенности
    quirks: List[str]  # ["always_bets_on_favorites", "loves_expresses", ...]
    
    @property
    def is_newbie(self) -> bool:
        return self.experience_level == "newbie"
    
    @property
    def is_experienced(self) -> bool:
        return self.experience_level == "experienced"


@dataclass
class SessionState:
    """Состояние текущей сессии"""
    session_id: str
    account_id: str
    started_at: datetime
    mood: LudikMood = LudikMood.CALM
    
    # Статистика сессии
    bets_placed: int = 0
    total_staked: float = 0.0
    total_won: float = 0.0
    total_lost: float = 0.0
    
    # Поведение
    pages_visited: List[str] = field(default_factory=list)
    time_on_site: timedelta = timedelta()
    last_bet_time: Optional[datetime] = None
    
    # Флаги
    visited_casino: bool = False
    watched_stream: bool = False
    made_mistake: bool = False
    
    @property
    def net_profit(self) -> float:
        return self.total_won - self.total_lost
    
    @property
    def win_rate(self) -> float:
        if self.bets_placed == 0:
            return 0.0
        return (self.total_won / (self.total_won + self.total_lost)) * 100 if (self.total_won + self.total_lost) > 0 else 0


@dataclass
class AccountHistory:
    """История аккаунта"""
    account_id: str
    created_at: datetime
    
    # Общая статистика
    total_bets: int = 0
    total_deposits: int = 0
    total_withdrawals: int = 0
    total_won: float = 0.0
    total_lost: float = 0.0
    
    # Паттерны
    avg_bets_per_day: float = 0.0
    avg_stake: float = 0.0
    favorite_leagues: List[str] = field(default_factory=list)
    favorite_markets: List[str] = field(default_factory=list)
    
    # Бан-сигналы
    warnings: List[str] = field(default_factory=list)
    limits_reduced: bool = False
    last_warning: Optional[datetime] = None
    
    @property
    def net_profit(self) -> float:
        return self.total_won - self.total_lost
    
    @property
    def win_rate(self) -> float:
        if self.total_bets == 0:
            return 0.0
        # Приблизительный win rate
        return (self.total_won / (self.total_won + self.total_lost)) * 100 if (self.total_won + self.total_lost) > 0 else 0
    
    @property
    def ban_risk(self) -> BanRiskLevel:
        """Оценка риска бана"""
        risk_score = 0
        
        # Слишком высокий win rate
        if self.win_rate > 60:
            risk_score += 30
        elif self.win_rate > 55:
            risk_score += 15
        
        # Мало ставок
        if self.total_bets < 20:
            risk_score += 20
        
        # Быстрый рост банка
        if self.net_profit > (self.total_deposits * 2):
            risk_score += 25
        
        # Предупреждения от БК
        risk_score += len(self.warnings) * 15
        
        if self.limits_reduced:
            risk_score += 30
        
        if risk_score >= 80:
            return BanRiskLevel.CRITICAL
        elif risk_score >= 50:
            return BanRiskLevel.HIGH
        elif risk_score >= 20:
            return BanRiskLevel.MEDIUM
        else:
            return BanRiskLevel.LOW


class LudikBehaviorEngine:
    """
    Движок поведения "реального лудика"
    """
    
    # Генератор профилей
    def generate_ludik_profile(
        self,
        account_id: str,
        bookmaker: str
    ) -> LudikProfile:
        """Генерация уникального профиля"""
        
        # Возраст и опыт
        age_ranges = ["18-25", "26-35", "36-50", "50+"]
        experience_levels = ["newbie", "regular", "experienced"]
        
        age = random.choice(age_ranges)
        experience = random.choices(
            experience_levels,
            weights=[0.3, 0.5, 0.2]  # 30% новичков, 50% обычных, 20% опытных
        )[0]
        
        # Предпочтения
        all_sports = ["football", "hockey", "tennis", "basketball", "volleyball"]
        all_markets = ["1X2", "Total", "Handicap", "Both Teams Score", "Correct Score"]
        
        preferred_sports = random.sample(all_sports, random.randint(2, 4))
        preferred_markets = random.sample(all_markets, random.randint(2, 3))
        
        # Финансы
        if experience == "newbie":
            avg_stake = random.uniform(0.03, 0.07)
            max_stake = random.uniform(0.10, 0.15)
        elif experience == "regular":
            avg_stake = random.uniform(0.02, 0.05)
            max_stake = random.uniform(0.08, 0.12)
        else:  # experienced
            avg_stake = random.uniform(0.01, 0.03)
            max_stake = random.uniform(0.05, 0.08)
        
        # Время активности
        active_hours = {
            "weekday": (random.randint(17, 20), random.randint(22, 23)),
            "weekend": (random.randint(10, 14), random.randint(22, 23))
        }
        
        # Эмоции
        tilt_prob = random.uniform(0.1, 0.4)
        chase = random.random() < 0.6  # 60% отыгрываются
        increase_after_win = random.random() < 0.5
        
        # Фишки
        all_quirks = [
            "always_bets_on_favorites",
            "loves_expresses",
            "hates_live_betting",
            "superstitious_about_numbers",
            "bets_on_home_teams_only",
            "always_rounds_stakes",
            "never_bets_on_derbies"
        ]
        quirks = random.sample(all_quirks, random.randint(1, 3))
        
        return LudikProfile(
            account_id=account_id,
            bookmaker=bookmaker,
            age_range=age,
            experience_level=experience,
            preferred_sports=preferred_sports,
            preferred_markets=preferred_markets,
            preferred_bet_types=["single", "express_2_3"],
            avg_stake_percent=avg_stake,
            max_stake_percent=max_stake,
            min_stake_percent=avg_stake * 0.3,
            active_hours=active_hours,
            avg_session_duration=random.randint(30, 120),
            bets_per_session=random.randint(2, 6),
            tilt_probability=tilt_prob,
            chase_losses=chase,
            increase_after_win=increase_after_win,
            quirks=quirks
        )
    
    def should_place_bet(
        self,
        profile: LudikProfile,
        state: SessionState,
        history: AccountHistory
    ) -> Tuple[bool, str]:
        """
        Решение: ставить сейчас или нет
        
        Returns:
            (should_bet, reason)
        """
        current_hour = datetime.utcnow().hour
        current_weekday = datetime.utcnow().weekday()
        
        # 1. Проверка времени активности
        if current_weekday < 5:  # Пн-Пт
            active_start, active_end = profile.active_hours["weekday"]
        else:  # Сб-Вс
            active_start, active_end = profile.active_hours["weekend"]
        
        if not (active_start <= current_hour <= active_end):
            return False, "Неактивное время"
        
        # 2. Проверка лимита ставок в сессии
        if state.bets_placed >= profile.bets_per_session:
            return False, "Лимит ставок в сессии"
        
        # 3. Проверка мин. паузы между ставками
        if state.last_bet_time:
            min_break = random.randint(30, 120)  # 30 мин - 2 часа
            elapsed = (datetime.utcnow() - state.last_bet_time).total_seconds() / 60
            
            if elapsed < min_break:
                return False, f"Мало времени прошло ({elapsed:.0f} мин из {min_break})"
        
        # 4. Проверка на "тильт"
        if state.net_profit < -profile.avg_stake_percent * 5:  # Проиграл 5 ставок
            if random.random() < profile.tilt_probability:
                return True, "ТИЛЬТ! Хочет отыграться"
            else:
                return False, "Решил остановиться после проигрыша"
        
        # 5. Проверка на усталость
        if state.time_on_site.total_seconds() / 60 > profile.avg_session_duration * 1.5:
            return False, "Устал, пора заканчивать"
        
        # 6. Эмуляция "сомнений"
        if random.random() < 0.1:  # 10% шанс сомнений
            return False, "Сомневается в ставке"
        
        return True, "Можно ставить"
    
    def calculate_stake(
        self,
        profile: LudikProfile,
        state: SessionState,
        bankroll: float,
        is_confident: bool = False
    ) -> float:
        """Расчет суммы ставки с учетом всех факторов"""
        
        # Базовая ставка
        base_percent = profile.avg_stake_percent
        
        # Корректировка по настроению
        if state.mood == LudikMood.AZART:
            base_percent *= random.uniform(1.2, 1.5)
        elif state.mood == LudikMood.TILT:
            base_percent *= random.uniform(1.3, 2.0)  # Отчаяние
        elif state.mood == LudikMood.CAREFUL:
            base_percent *= random.uniform(0.5, 0.8)
        
        # Корректировка по результату сессии
        if state.net_profit > 0:
            # После выигрыша
            if profile.increase_after_win:
                base_percent *= random.uniform(1.1, 1.3)
        else:
            # После проигрыша
            if profile.chase_losses:
                base_percent *= random.uniform(1.2, 1.5)  # Отыграться
        
        # Уверенность в ставке
        if is_confident:
            base_percent *= random.uniform(1.1, 1.3)
        
        # Рандомизация (люди не ставят всегда одинаково)
        base_percent *= random.uniform(0.8, 1.2)
        
        # Ограничения
        stake = bankroll * base_percent
        stake = max(stake, bankroll * profile.min_stake_percent)
        stake = min(stake, bankroll * profile.max_stake_percent)
        
        # "Человеческое" округление (не всегда ровные числа)
        if random.random() < 0.7:  # 70% ставок округленные
            stake = round(stake / 100) * 100
        else:  # 30% неокругленные
            stake = round(stake / 50) * 50
        
        return int(stake)
    
    def update_mood(
        self,
        profile: LudikProfile,
        state: SessionState,
        last_bet_won: bool
    ) -> LudikMood:
        """Обновление настроения после ставки"""
        
        if last_bet_won:
            # Выигрыш
            if state.net_profit > 0:
                return random.choice([LudikMood.AZART, LudikMood.CAREFUL])
            else:
                return LudikMood.CALM
        else:
            # Проигрыш
            if state.net_profit < -profile.avg_stake_percent * 3:
                # Сильный проигрыш
                if random.random() < profile.tilt_probability:
                    return LudikMood.TILT
                else:
                    return LudikMood.CAREFUL
            else:
                return LudikMood.CALM
    
    def generate_human_mistake(self) -> Dict[str, Any]:
        """Генерация "человеческой" ошибки"""
        mistakes = [
            {"type": "typo", "description": "Опечатка в сумме ставки"},
            {"type": "wrong_market", "description": "Выбрал не тот рынок"},
            {"type": "wrong_team", "description": "Перепутал команды"},
            {"type": "double_click", "description": "Случайный двойной клик"},
            {"type": "navigation_error", "description": "Зашел не на ту страницу"}
        ]
        
        return random.choice(mistakes)


class AntiBanProtection:
    """
    Комплексная защита от бана
    """
    
    def __init__(self):
        self.behavior_engine = LudikBehaviorEngine()
        self.profiles: Dict[str, LudikProfile] = {}
        self.sessions: Dict[str, SessionState] = {}
        self.histories: Dict[str, AccountHistory] = {}
    
    def register_account(
        self,
        account_id: str,
        bookmaker: str,
        created_at: datetime
    ):
        """Регистрация аккаунта в системе защиты"""
        
        # Создание профиля
        profile = self.behavior_engine.generate_ludik_profile(
            account_id, bookmaker
        )
        self.profiles[account_id] = profile
        
        # Создание истории
        history = AccountHistory(
            account_id=account_id,
            created_at=created_at
        )
        self.histories[account_id] = history
        
        logger.info(f"🎭 Зарегистрирован аккаунт {account_id} с профилем {profile.experience_level}")
    
    def start_session(self, account_id: str) -> SessionState:
        """Начало сессии"""
        session = SessionState(
            session_id=f"session_{account_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            account_id=account_id,
            started_at=datetime.utcnow()
        )
        
        self.sessions[account_id] = session
        
        # "Прогулка" по сайту в начале сессии
        asyncio.create_task(self._warmup_session(account_id))
        
        return session
    
    async def _warmup_session(self, account_id: str):
        """Прогрев сессии (имитация прихода на сайт)"""
        session = self.sessions.get(account_id)
        if not session:
            return
        
        profile = self.profiles.get(account_id)
        if not profile:
            return
        
        # Посещение случайных страниц
        pages = ["/results", "/statistics", "/promotions", "/news"]
        
        for page in random.sample(pages, random.randint(1, 3)):
            session.pages_visited.append(page)
            await asyncio.sleep(random.uniform(30, 120))  # "Чтение" страницы
        
        logger.debug(f"🔥 Сессия {account_id} прогрета")
    
    async def should_place_bet(
        self,
        account_id: str,
        bet_context: Dict[str, Any]
    ) -> Tuple[bool, str]:
        """
        Решение: ставить или нет
        
        Args:
            account_id: ID аккаунта
            bet_context: Контекст ставки (вилка, коридор, обычная)
        
        Returns:
            (should_bet, reason)
        """
        profile = self.profiles.get(account_id)
        session = self.sessions.get(account_id)
        history = self.histories.get(account_id)
        
        if not all([profile, session, history]):
            return False, "Аккаунт не зарегистрирован"
        
        # 1. Проверка от движка поведения
        should_bet, reason = self.behavior_engine.should_place_bet(
            profile, session, history
        )
        
        if not should_bet:
            return False, reason
        
        # 2. Проверка риска бана
        if history.ban_risk == BanRiskLevel.CRITICAL:
            return False, "КРИТИЧЕСКИЙ риск бана — пауза!"
        
        # 3. Проверка: не слишком ли много вилок
        if bet_context.get("is_fork", False):
            # Считаем вилки за сегодня
            forks_today = self._count_forks_today(account_id)
            
            if forks_today > 3:  # Больше 3 вилок в день — подозрительно
                if random.random() < 0.5:  # 50% шанс пропустить
                    return False, "Слишком много вилок сегодня"
        
        # 4. Проверка: не сразу ли после депозита
        if self._just_deposited(account_id, minutes=30):
            if random.random() < 0.7:  # 70% шанс подождать
                return False, "Только что депозит — надо подождать"
        
        return True, "OK"
    
    def calculate_human_stake(
        self,
        account_id: str,
        bankroll: float,
        is_confident: bool = False
    ) -> int:
        """Расчет "человеческой" суммы ставки"""
        profile = self.profiles.get(account_id)
        session = self.sessions.get(account_id)
        
        if not profile or not session:
            return int(bankroll * 0.05)
        
        return self.behavior_engine.calculate_stake(
            profile, session, bankroll, is_confident
        )
    
    async def simulate_human_behavior(
        self,
        account_id: str,
        page: Any  # Playwright page
    ):
        """Симуляция человеческого поведения на сайте"""
        session = self.sessions.get(account_id)
        
        if not session:
            return
        
        # 1. Случайные движения мыши
        await self._random_mouse_movement(page)
        
        # 2. Скроллинг
        await self._random_scroll(page)
        
        # 3. Посещение других разделов
        if random.random() < 0.3:  # 30% сессий
            await self._visit_random_section(page, session)
        
        # 4. Иногда казино
        if random.random() < 0.15 and not session.visited_casino:
            await self._visit_casino(page, session)
            session.visited_casino = True
        
        # 5. Иногда просмотр трансляции
        if random.random() < 0.2 and not session.watched_stream:
            await self._watch_stream(page, session)
            session.watched_stream = True
        
        # 6. Иногда ошибка
        if random.random() < 0.05 and not session.made_mistake:
            mistake = self.behavior_engine.generate_human_mistake()
            logger.debug(f"🤦 Человеческая ошибка: {mistake['description']}")
            session.made_mistake = True
        
        session.time_on_site = datetime.utcnow() - session.started_at
    
    async def _random_mouse_movement(self, page: Any):
        """Случайные движения мыши"""
        for _ in range(random.randint(3, 8)):
            x = random.randint(100, 800)
            y = random.randint(100, 600)
            await page.mouse.move(x, y)
            await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def _random_scroll(self, page: Any):
        """Случайный скроллинг"""
        for _ in range(random.randint(2, 5)):
            await page.mouse.wheel(0, random.randint(100, 500))
            await asyncio.sleep(random.uniform(1.0, 3.0))
    
    async def _visit_random_section(self, page: Any, session: SessionState):
        """Посещение случайного раздела"""
        sections = ["/results", "/statistics", "/news", "/promotions"]
        section = random.choice(sections)
        
        session.pages_visited.append(section)
        # Имитация перехода
        await asyncio.sleep(random.uniform(30, 120))
    
    async def _visit_casino(self, page: Any, session: SessionState):
        """Посещение казино"""
        logger.debug("🎰 Заход в казино")
        session.pages_visited.append("/casino")
        await asyncio.sleep(random.uniform(60, 300))
    
    async def _watch_stream(self, page: Any, session: SessionState):
        """Просмотр трансляции"""
        logger.debug("📺 Просмотр трансляции")
        session.pages_visited.append("/live")
        await asyncio.sleep(random.uniform(300, 1800))  # 5-30 минут
    
    def record_bet(
        self,
        account_id: str,
        stake: float,
        odds: float,
        won: bool,
        profit: float,
        bet_type: str = "fork"
    ):
        """Запись ставки в историю"""
        session = self.sessions.get(account_id)
        history = self.histories.get(account_id)
        
        if session:
            session.bets_placed += 1
            session.total_staked += stake
            session.last_bet_time = datetime.utcnow()
            
            if won:
                session.total_won += profit
            else:
                session.total_lost += stake
            
            # Обновление настроения
            profile = self.profiles.get(account_id)
            if profile:
                session.mood = self.behavior_engine.update_mood(
                    profile, session, won
                )
        
        if history:
            history.total_bets += 1
            history.total_won += profit if won else 0
            history.total_lost += stake if not won else 0
    
    def record_deposit(self, account_id: str, amount: float):
        """Запись депозита"""
        history = self.histories.get(account_id)
        if history:
            history.total_deposits += 1
    
    def record_withdrawal(self, account_id: str, amount: float):
        """Запись вывода"""
        history = self.histories.get(account_id)
        if history:
            history.total_withdrawals += 1
    
    def should_withdraw(self, account_id: str) -> Tuple[bool, str]:
        """Решение: выводить деньги или нет"""
        history = self.histories.get(account_id)
        session = self.sessions.get(account_id)
        
        if not history or not session:
            return False, "Нет данных"
        
        # 1. Не выводить сразу после отыгрыша
        if session.net_profit > 0:
            days_since_last_bet = (
                datetime.utcnow() - session.last_bet_time
            ).days if session.last_bet_time else 999
            
            if days_since_last_bet < 2:
                return False, "Слишком рано после отыгрыша"
        
        # 2. Не выводить весь банк
        withdraw_percent = session.net_profit / session.total_staked if session.total_staked > 0 else 0
        
        if withdraw_percent > 0.8:  # Больше 80% профита — подозрительно
            return False, "Слишком большой процент вывода"
        
        # 3. Проверка риска бана
        if history.ban_risk in [BanRiskLevel.HIGH, BanRiskLevel.CRITICAL]:
            return True, "ВЫВОДИ! Высокий риск бана!"
        
        return False, "Можно не выводить"
    
    def _count_forks_today(self, account_id: str) -> int:
        """Подсчет вилок за сегодня"""
        # В реальной реализации — запрос к БД
        return random.randint(0, 5)
    
    def _just_deposited(self, account_id: str, minutes: int = 30) -> bool:
        """Проверка: был ли недавно депозит"""
        # В реальной реализации — проверка истории
        return random.random() < 0.2
    
    def get_ban_risk_report(self, account_id: str) -> Dict[str, Any]:
        """Отчет по риску бана"""
        history = self.histories.get(account_id)
        
        if not history:
            return {"error": "Аккаунт не найден"}
        
        return {
            "risk_level": history.ban_risk.value,
            "win_rate": history.win_rate,
            "total_bets": history.total_bets,
            "net_profit": history.net_profit,
            "warnings": len(history.warnings),
            "limits_reduced": history.limits_reduced,
            "recommendations": self._get_recommendations(history)
        }
    
    def _get_recommendations(self, history: AccountHistory) -> List[str]:
        """Рекомендации по снижению риска"""
        recommendations = []
        
        if history.win_rate > 60:
            recommendations.append("⚠️ Сделай несколько проигрышных ставок")
        
        if history.total_bets < 20:
            recommendations.append("📊 Нужно больше ставок для статистики")
        
        if history.net_profit > history.total_deposits * 2:
            recommendations.append("💸 Выведи часть профита")
        
        if history.limits_reduced:
            recommendations.append("🔴 Аккаунт под наблюдением — минимизируй активность")
        
        return recommendations


# Глобальный объект
anti_ban_protection = AntiBanProtection()
