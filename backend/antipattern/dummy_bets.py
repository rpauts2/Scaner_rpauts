"""
Dummy Bets Module
Имитация «обычного игрока» для отвода глаз от антифрода
"""
import asyncio
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger


@dataclass
class DummyBetConfig:
    """Конфигурация «глупых» ставок"""
    # Частота «глупых» ставок
    dummy_bets_per_day: int = 1
    
    # Максимальная сумма «глупой» ставки
    max_dummy_stake: float = 500.0  # 500₽
    
    # Минимальная сумма
    min_dummy_stake: float = 100.0
    
    # Типы «глупых» ставок
    bet_types: List[str] = field(default_factory=lambda: [
        "single_favorite",      # Ставка на явного фаворита
        "express_small",        # Маленький экспресс
        "live_random",          # Случайная live-ставка
        "casino_spin"           # Прокрутка в казино
    ])
    
    # Вероятности типов
    type_probabilities: Dict[str, float] = field(default_factory=lambda: {
        "single_favorite": 0.4,
        "express_small": 0.3,
        "live_random": 0.2,
        "casino_spin": 0.1
    })
    
    # Время для «глупых» ставок
    preferred_hours: List[int] = field(default_factory=lambda: list(range(18, 23)))  # 18:00-23:00


@dataclass
class PlayerProfile:
    """Профиль «обычного игрока»"""
    # Игровые привычки
    avg_stake_size: float = 1000.0
    max_stake_size: float = 5000.0
    min_stake_size: float = 100.0
    
    # Предпочтения
    favorite_sports: List[str] = field(default_factory=lambda: ["football", "hockey"])
    favorite_leagues: List[str] = field(default_factory=lambda: [
        "Premier League", "La Liga", "KHL"
    ])
    
    # Паттерны
    avg_bets_per_day: int = 3
    peak_hours: List[int] = field(default_factory=lambda: list(range(19, 23)))
    
    # Эмоциональность
    chase_losses: bool = True  # Отыгрывается после проигрыша
    increase_after_win: bool = True  # Повышает ставку после выигрыша
    
    # Статистика
    total_bets: int = 0
    won_bets: int = 0
    lost_bets: int = 0
    last_bet_time: Optional[datetime] = None


class DummyBetsGenerator:
    """Генератор «глупых» ставок"""
    
    def __init__(self, config: DummyBetConfig):
        self.config = config
        self.profiles: Dict[str, PlayerProfile] = {}
        self.dummy_history: List[Dict[str, Any]] = []
    
    def create_profile(self, account_id: str) -> PlayerProfile:
        """Создание профиля игрока для аккаунта"""
        profile = PlayerProfile(
            avg_stake_size=random.uniform(500, 1500),
            max_stake_size=random.uniform(3000, 7000),
            favorite_sports=random.sample(["football", "hockey", "basketball", "tennis"], k=2),
            favorite_leagues=random.sample([
                "Premier League", "La Liga", "Serie A", "KHL", "NHL", "NBA"
            ], k=3)
        )
        
        self.profiles[account_id] = profile
        logger.info(f"Создан профиль игрока для {account_id}")
        
        return profile
    
    async def generate_dummy_bet(
        self,
        account_id: str,
        available_events: List[Dict]
    ) -> Optional[Dict[str, Any]]:
        """
        Генерация «глупой» ставки
        
        Args:
            account_id: ID аккаунта
            available_events: Доступные события для ставок
        
        Returns:
            Конфигурация «глупой» ставки или None
        """
        profile = self.profiles.get(account_id)
        if not profile:
            profile = self.create_profile(account_id)
        
        # Проверка времени
        if not self._is_preferred_time(profile):
            return None
        
        # Выбор типа «глупой» ставки
        bet_type = self._choose_bet_type()
        
        # Генерация ставки в зависимости от типа
        if bet_type == "single_favorite":
            return await self._generate_single_favorite(profile, available_events)
        
        elif bet_type == "express_small":
            return await self._generate_express_small(profile, available_events)
        
        elif bet_type == "live_random":
            return await self._generate_live_random(profile, available_events)
        
        elif bet_type == "casino_spin":
            return await self._generate_casino_spin(profile)
        
        return None
    
    def _is_preferred_time(self, profile: PlayerProfile) -> bool:
        """Проверка предпочтительного времени"""
        current_hour = datetime.utcnow().hour
        
        # Проверка пиковых часов
        if current_hour in profile.peak_hours:
            return True
        
        # Проверка предпочтительных часов из конфига
        if current_hour in self.config.preferred_hours:
            return True
        
        return False
    
    def _choose_bet_type(self) -> str:
        """Выбор типа ставки"""
        types = list(self.config.type_probabilities.keys())
        probs = list(self.config.type_probabilities.values())
        return random.choices(types, weights=probs, k=1)[0]
    
    async def _generate_single_favorite(
        self,
        profile: PlayerProfile,
        events: List[Dict]
    ) -> Optional[Dict[str, Any]]:
        """Ставка на явного фаворита"""
        # Фильтрация событий с явным фаворитом
        favorite_events = []
        
        for event in events:
            odds = event.get("odds", [])
            
            # Поиск коэффициентов на фаворита
            for odd in odds:
                if odd.get("selection") in ["1", "2"] and odd.get("value", 0) < 1.5:
                    favorite_events.append((event, odd))
        
        if not favorite_events:
            return None
        
        # Выбор случайного события
        event, odd = random.choice(favorite_events)
        
        # Расчет суммы ставки
        stake = random.uniform(
            self.config.min_dummy_stake,
            self.config.max_dummy_stake
        )
        
        bet = {
            "type": "single_favorite",
            "bookmaker": event["bookmaker"],
            "event_id": event["id"],
            "market": "1X2",
            "selection": odd["selection"],
            "odds": odd["value"],
            "stake": stake,
            "reason": "Ставка на фаворита (имитация попана)"
        }
        
        logger.debug(f"Сгенерирована dummy-ставка: {bet}")
        return bet
    
    async def _generate_express_small(
        self,
        profile: PlayerProfile,
        events: List[Dict]
    ) -> Optional[Dict[str, Any]]:
        """Маленький экспресс (2-3 события)"""
        # Выбор 2-3 случайных событий
        num_events = random.randint(2, 3)
        
        if len(events) < num_events:
            return None
        
        selected_events = random.sample(events, num_events)
        
        # Формирование экспресса
        legs = []
        total_odds = 1.0
        
        for event in selected_events:
            # Выбор случайного исхода с кэфом 1.3-2.0
            odds = event.get("odds", [])
            suitable_odds = [
                o for o in odds
                if 1.3 <= o.get("value", 0) <= 2.0
            ]
            
            if suitable_odds:
                odd = random.choice(suitable_odds)
                legs.append({
                    "event_id": event["id"],
                    "selection": odd["selection"],
                    "odds": odd["value"]
                })
                total_odds *= odd["value"]
        
        if not legs:
            return None
        
        # Расчет суммы
        stake = random.uniform(
            self.config.min_dummy_stake,
            self.config.max_dummy_stake * 0.5  # Меньше для экспрессов
        )
        
        bet = {
            "type": "express_small",
            "legs": legs,
            "total_odds": total_odds,
            "stake": stake,
            "reason": "Маленький экспресс (имитация попана)"
        }
        
        logger.debug(f"Сгенерирован dummy-экспресс: {bet}")
        return bet
    
    async def _generate_live_random(
        self,
        profile: PlayerProfile,
        events: List[Dict]
    ) -> Optional[Dict[str, Any]]:
        """Случайная live-ставка"""
        # Фильтрация live-событий
        live_events = [e for e in events if e.get("is_live", False)]
        
        if not live_events:
            return None
        
        # Выбор случайного live-события
        event = random.choice(live_events)
        
        # Выбор случайного рынка
        odds = event.get("odds", [])
        if not odds:
            return None
        
        odd = random.choice(odds)
        
        # Сумма ставки (меньше для live)
        stake = random.uniform(
            self.config.min_dummy_stake,
            self.config.max_dummy_stake * 0.7
        )
        
        bet = {
            "type": "live_random",
            "bookmaker": event["bookmaker"],
            "event_id": event["id"],
            "market": odd["market"],
            "selection": odd["selection"],
            "odds": odd["value"],
            "stake": stake,
            "reason": "Случайная live-ставка (имитация азарта)"
        }
        
        logger.debug(f"Сгенерирована dummy-live ставка: {bet}")
        return bet
    
    async def _generate_casino_spin(
        self,
        profile: PlayerProfile
    ) -> Optional[Dict[str, Any]]:
        """Прокрутка в казино"""
        # Сумма для казино (минимальная)
        stake = random.uniform(50, 200)
        
        bet = {
            "type": "casino_spin",
            "game": random.choice(["slots", "roulette", "blackjack"]),
            "stake": stake,
            "reason": "Прокрутка в казино (отвод глаз)"
        }
        
        logger.debug(f"Сгенерирована dummy-казино ставка: {bet}")
        return bet
    
    def record_dummy_bet(self, account_id: str, bet: Dict[str, Any], result: str):
        """Запись «глупой» ставки в историю"""
        self.dummy_history.append({
            "account_id": account_id,
            "bet": bet,
            "result": result,  # "won", "lost", "pending"
            "timestamp": datetime.utcnow()
        })
        
        # Обновление статистики профиля
        profile = self.profiles.get(account_id)
        if profile:
            profile.total_bets += 1
            if result == "won":
                profile.won_bets += 1
            elif result == "lost":
                profile.lost_bets += 1
    
    def should_make_dummy_bet(self, account_id: str) -> bool:
        """
        Решение о необходимости «глупой» ставки
        
        Проверяет:
        - Сколько «глупых» ставок было сегодня
        - Профиль игрока
        - Время суток
        """
        profile = self.profiles.get(account_id)
        if not profile:
            return False
        
        # Подсчет ставок за сегодня
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        bets_today = sum(
            1 for b in self.dummy_history
            if b["account_id"] == account_id and b["timestamp"] >= today
        )
        
        # Проверка лимита
        if bets_today >= self.config.dummy_bets_per_day:
            return False
        
        # Вероятность (чтобы не каждый день)
        if random.random() > 0.7:  # 70% шанс
            return False
        
        return True
    
    def get_profile_stats(self, account_id: str) -> Dict[str, Any]:
        """Статистика профиля игрока"""
        profile = self.profiles.get(account_id)
        if not profile:
            return {}
        
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        bets_today = sum(
            1 for b in self.dummy_history
            if b["account_id"] == account_id and b["timestamp"] >= today
        )
        
        return {
            "total_bets": profile.total_bets,
            "won_bets": profile.won_bets,
            "lost_bets": profile.lost_bets,
            "win_rate": profile.won_bets / profile.total_bets if profile.total_bets > 0 else 0,
            "dummy_bets_today": bets_today,
            "avg_stake": profile.avg_stake_size,
            "favorite_sports": profile.favorite_sports
        }


class DummyBetsScheduler:
    """Планировщик «глупых» ставок"""
    
    def __init__(self, generator: DummyBetsGenerator):
        self.generator = generator
        self.tasks: Dict[str, asyncio.Task] = {}
    
    async def schedule_dummy_bets(
        self,
        account_ids: List[str],
        events_provider: callable
    ):
        """
        Планирование «глупых» ставок для аккаунтов
        
        Args:
            account_ids: Список ID аккаунтов
            events_provider: Функция для получения доступных событий
        """
        for account_id in account_ids:
            if self.generator.should_make_dummy_bet(account_id):
                events = await events_provider()
                bet = await self.generator.generate_dummy_bet(account_id, events)
                
                if bet:
                    logger.info(f"Dummy-ставка для {account_id}: {bet['type']}")
                    # Здесь должна быть логика размещения ставки
                    # await place_bet(bet)
    
    def start_auto_scheduler(self, account_ids: List[str], events_provider: callable):
        """Запуск авто-планировщика"""
        async def scheduler_loop():
            while True:
                await self.schedule_dummy_bets(account_ids, events_provider)
                await asyncio.sleep(3600)  # Проверка каждый час
        
        task = asyncio.create_task(scheduler_loop())
        self.tasks["scheduler"] = task
        logger.info("Запущен авто-планировщик dummy-ставок")


# Глобальный генератор
dummy_bets_generator = DummyBetsGenerator(DummyBetConfig())
dummy_bets_scheduler = DummyBetsScheduler(dummy_bets_generator)
