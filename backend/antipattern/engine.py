"""
Anti-Pattern Engine
Симуляция человеческой активности во времени
Защита от детекции по временным паттернам
"""
import asyncio
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger


class ActivityState(Enum):
    """Состояния активности"""
    ACTIVE = "active"  # Нормальная активность
    PASSIVE = "passive"  # Вялый просмотр
    SLEEP = "sleep"  # «Сон»
    BREAK = "break"  # Перерыв
    INTENSE = "intense"  # Активная сессия


@dataclass
class ActivityConfig:
    """Конфигурация анти-паттернов"""
    # Минимальное время между ставками (секунды)
    min_bet_interval: int = 180  # 3 минуты
    
    # Максимальное время между ставками (секунды)
    max_bet_interval: int = 900  # 15 минут
    
    # Вероятности состояний
    state_probabilities: Dict[ActivityState, float] = field(default_factory=lambda: {
        ActivityState.ACTIVE: 0.6,
        ActivityState.PASSIVE: 0.2,
        ActivityState.BREAK: 0.1,
        ActivityState.INTENSE: 0.1
    })
    
    # Длительность состояний (минуты)
    state_durations: Dict[ActivityState, tuple] = field(default_factory=lambda: {
        ActivityState.ACTIVE: (30, 120),    # 30 мин - 2 часа
        ActivityState.PASSIVE: (15, 60),     # 15 мин - 1 час
        ActivityState.BREAK: (5, 30),        # 5-30 мин перерыв
        ActivityState.INTENSE: (10, 30),     # 10-30 мин активной сессии
        ActivityState.SLEEP: (120, 480)      # 2-8 часов «сна»
    })
    
    # «Часы работы» (имитация обычного пользователя)
    active_hours: tuple = (8, 23)  # 8:00 - 23:00
    
    # Обеденный перерыв
    lunch_break: Optional[tuple] = (13, 14)  # 13:00 - 14:00
    
    # Выходные (0 = понедельник, 6 = воскресенье)
    weekend_days: List[int] = field(default_factory=lambda: [6])  # Воскресенье
    
    # Максимум ставок в час
    max_bets_per_hour: int = 20
    
    # Максимум ставок в день
    max_bets_per_day: int = 100


@dataclass
class ActivitySession:
    """Сессия активности"""
    state: ActivityState
    started_at: datetime
    expected_duration: timedelta
    bets_count: int = 0
    last_bet_time: Optional[datetime] = None
    
    @property
    def elapsed(self) -> timedelta:
        return datetime.utcnow() - self.started_at
    
    @property
    def is_expired(self) -> bool:
        return self.elapsed >= self.expected_duration


class AntiPatternEngine:
    """
    Движок симуляции человеческой активности
    """
    
    def __init__(self, config: ActivityConfig):
        self.config = config
        self.current_session: Optional[ActivitySession] = None
        self.current_state: ActivityState = ActivityState.ACTIVE
        
        # История активности
        self.sessions: List[ActivitySession] = []
        self.bet_history: List[datetime] = []
        
        # Статистика
        self.total_active_time = timedelta()
        self.total_bets = 0
        
        # Запуск
        self._start_new_session()
    
    def _start_new_session(self):
        """Запуск новой сессии"""
        # Выбор следующего состояния
        self.current_state = self._choose_next_state()
        
        # Проверка «часов работы»
        if not self._is_within_active_hours():
            self.current_state = ActivityState.SLEEP
        
        # Проверка выходных
        if self._is_weekend():
            if random.random() < 0.7:  # 70% шанс отдыха в выходной
                self.current_state = ActivityState.SLEEP
        
        # Длительность сессии
        min_dur, max_dur = self.config.state_durations.get(
            self.current_state, (30, 60)
        )
        duration = timedelta(minutes=random.randint(min_dur, max_dur))
        
        self.current_session = ActivitySession(
            state=self.current_state,
            started_at=datetime.utcnow(),
            expected_duration=duration
        )
        
        logger.debug(f"Новая сессия: {self.current_state.value} на {duration}")
    
    def _choose_next_state(self) -> ActivityState:
        """Выбор следующего состояния"""
        states = list(self.config.state_probabilities.keys())
        probs = list(self.config.state_probabilities.values())
        return random.choices(states, weights=probs, k=1)[0]
    
    def _is_within_active_hours(self) -> bool:
        """Проверка «часов работы»"""
        current_hour = datetime.utcnow().hour
        start, end = self.config.active_hours
        return start <= current_hour < end
    
    def _is_weekend(self) -> bool:
        """Проверка выходного дня"""
        weekday = datetime.utcnow().weekday()
        return weekday in self.config.weekend_days
    
    def _is_lunch_time(self) -> bool:
        """Проверка обеденного времени"""
        if not self.config.lunch_break:
            return False
        
        current_hour = datetime.utcnow().hour
        start, end = self.config.lunch_break
        return start <= current_hour < end
    
    async def get_next_bet_delay(self) -> float:
        """
        Получение задержки до следующей ставки
        
        Returns:
            Задержка в секундах
        """
        # Проверка сессии
        if not self.current_session or self.current_session.is_expired:
            self._start_new_session()
            # Если перешли в сон — длинная задержка
            if self.current_state == ActivityState.SLEEP:
                return random.uniform(3600, 14400)  # 1-4 часа
        
        # Проверка состояния
        if self.current_state == ActivityState.SLEEP:
            return random.uniform(3600, 14400)  # 1-4 часа
        
        if self.current_state == ActivityState.BREAK:
            return random.uniform(300, 1800)  # 5-30 минут
        
        if self.current_state == ActivityState.PASSIVE:
            # В пассивном режиме ставки реже
            return random.uniform(
                self.config.min_bet_interval * 2,
                self.config.max_bet_interval * 2
            )
        
        # Активный или интенсивный режим
        if self.current_state in (ActivityState.ACTIVE, ActivityState.INTENSE):
            # Проверка лимитов
            if self._check_bet_limits():
                # Лимит достигнут — длинная пауза
                return random.uniform(1800, 3600)  # 30-60 минут
            
            # Нормальная задержка с рандомизацией
            base_delay = random.uniform(
                self.config.min_bet_interval,
                self.config.max_bet_interval
            )
            
            # Интенсивный режим — чаще
            if self.current_state == ActivityState.INTENSE:
                base_delay *= 0.5
            
            # Обеденный перерыв
            if self._is_lunch_time():
                if random.random() < 0.5:  # 50% шанс перерыва на обед
                    return random.uniform(1800, 3600)
            
            return base_delay
        
        return random.uniform(
            self.config.min_bet_interval,
            self.config.max_bet_interval
        )
    
    def _check_bet_limits(self) -> bool:
        """Проверка лимитов ставок"""
        now = datetime.utcnow()
        
        # Ставок в час
        hour_ago = now - timedelta(hours=1)
        bets_last_hour = sum(1 for t in self.bet_history if t > hour_ago)
        
        if bets_last_hour >= self.config.max_bets_per_hour:
            logger.debug("Достигнут лимит ставок в час")
            return True
        
        # Ставок в день
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        bets_today = sum(1 for t in self.bet_history if t > day_start)
        
        if bets_today >= self.config.max_bets_per_day:
            logger.debug("Достигнут лимит ставок в день")
            return True
        
        return False
    
    def record_bet(self):
        """Запись ставки"""
        now = datetime.utcnow()
        self.bet_history.append(now)
        self.total_bets += 1
        
        if self.current_session:
            self.current_session.bets_count += 1
            self.current_session.last_bet_time = now
        
        # Очистка старой истории (храним 24 часа)
        cutoff = now - timedelta(hours=24)
        self.bet_history = [t for t in self.bet_history if t > cutoff]
    
    def should_skip_bet(self, fork_profit: float) -> bool:
        """
        Решение о пропуске вилки
        
        Args:
            fork_profit: Доходность вилки (%)
        
        Returns:
            True если пропустить
        """
        # В пассивном режиме пропускаем больше
        if self.current_state == ActivityState.PASSIVE:
            if fork_profit < 3.0:  # Только вилки > 3%
                return True
        
        # В режиме перерыва пропускаем всё
        if self.current_state == ActivityState.BREAK:
            return True
        
        # В режиме сна пропускаем всё
        if self.current_state == ActivityState.SLEEP:
            return True
        
        # Проверка лимитов
        if self._check_bet_limits():
            return True
        
        return False
    
    def get_current_state_info(self) -> Dict[str, Any]:
        """Информация о текущем состоянии"""
        if not self.current_session:
            return {"state": "unknown"}
        
        return {
            "state": self.current_state.value,
            "session_elapsed": self.current_session.elapsed.total_seconds() / 60,  # минуты
            "session_duration": self.current_session.expected_duration.total_seconds() / 60,
            "bets_in_session": self.current_session.bets_count,
            "last_bet": self.current_session.last_bet_time.isoformat() 
                if self.current_session.last_bet_time else None,
            "is_lunch_time": self._is_lunch_time(),
            "is_weekend": self._is_weekend(),
            "is_active_hours": self._is_within_active_hours()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика движка"""
        now = datetime.utcnow()
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        
        bets_today = sum(1 for t in self.bet_history if t > day_start)
        bets_last_hour = sum(1 for t in self.bet_history if t > now - timedelta(hours=1))
        
        return {
            "current_state": self.current_state.value,
            "total_bets": self.total_bets,
            "bets_today": bets_today,
            "bets_last_hour": bets_last_hour,
            "total_sessions": len(self.sessions),
            "active_time_hours": self.total_active_time.total_seconds() / 3600,
            "limits": {
                "max_per_hour": self.config.max_bets_per_hour,
                "max_per_day": self.config.max_bets_per_day,
                "hour_remaining": self.config.max_bets_per_hour - bets_last_hour,
                "day_remaining": self.config.max_bets_per_day - bets_today
            }
        }


class ActivityScheduler:
    """
    Планировщик активности для нескольких аккаунтов
    """
    
    def __init__(self):
        self.engines: Dict[str, AntiPatternEngine] = {}
        self.global_config: Optional[ActivityConfig] = None
    
    def add_account(self, account_id: str, config: Optional[ActivityConfig] = None):
        """Добавление аккаунта"""
        cfg = config or self.global_config or ActivityConfig()
        self.engines[account_id] = AntiPatternEngine(cfg)
        logger.info(f"Добавлен аккаунт {account_id} в планировщик")
    
    async def get_next_action(self, account_id: str) -> Dict[str, Any]:
        """
        Получение следующего действия для аккаунта
        
        Returns:
            {"action": "bet"|"wait", "delay": seconds, "reason": "..."}
        """
        engine = self.engines.get(account_id)
        if not engine:
            return {"action": "wait", "delay": 3600, "reason": "Аккаунт не найден"}
        
        # Получение задержки
        delay = await engine.get_next_bet_delay()
        
        # Решение
        if delay > 1800:  # > 30 минут
            return {
                "action": "wait",
                "delay": delay,
                "reason": f"Состояние: {engine.current_state.value}"
            }
        
        return {
            "action": "bet",
            "delay": delay,
            "reason": f"Готов к ставке ({engine.current_state.value})"
        }
    
    def get_all_accounts_status(self) -> Dict[str, Dict[str, Any]]:
        """Статус всех аккаунтов"""
        return {
            account_id: engine.get_current_state_info()
            for account_id, engine in self.engines.items()
        }


# Глобальный scheduler
activity_scheduler = ActivityScheduler()
