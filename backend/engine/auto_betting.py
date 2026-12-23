"""
GHOST IMPERIUM - Auto Betting Engine
Автоматическое размещение ставок через Playwright
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger
import random


class BetStatus(Enum):
    """Статус ставки"""
    PENDING = "pending"
    PLACING = "placing"
    PLACED = "placed"
    WON = "won"
    LOST = "lost"
    CANCELLED = "cancelled"
    ERROR = "error"


class BetType(Enum):
    """Тип ставки"""
    FORK = "fork"
    MIDDLE = "middle"
    EXPRESS = "express"
    VALUE = "value"
    BONUS = "bonus"


@dataclass
class BetLeg:
    """Одна нога ставки"""
    bookmaker: str
    event_id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    market: str
    selection: str
    odds: float
    stake: float
    handicap: Optional[float] = None
    status: BetStatus = BetStatus.PENDING
    placed_at: Optional[datetime] = None
    bet_id: Optional[str] = None


@dataclass
class BetSlip:
    """Купон ставки"""
    id: str
    bet_type: BetType
    legs: List[BetLeg]
    total_stake: float
    potential_payout: float
    profit_percent: float
    status: BetStatus = BetStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    placed_at: Optional[datetime] = None
    result_at: Optional[datetime] = None
    actual_profit: float = 0.0


@dataclass
class AutoBettingConfig:
    """Конфигурация авто-ставок"""
    enabled: bool = True
    max_stake_per_bet: float = 5000.0
    max_daily_stake: float = 50000.0
    max_bets_per_hour: int = 10
    min_odds: float = 1.5
    max_odds: float = 10.0
    min_profit_percent: float = 1.0
    max_profit_percent: float = 15.0
    delay_between_bets: Tuple[int, int] = (30, 120)  # секунды
    warmup_enabled: bool = True
    warmup_bets: int = 5
    anti_detect_enabled: bool = True


class AutoBettingEngine:
    """
    Движок автоматических ставок
    Интегрируется со сканером, экспрессами, коридорами и бонусами
    """
    
    def __init__(self, config: AutoBettingConfig = None):
        self.config = config or AutoBettingConfig()
        
        # Состояние
        self.is_active = False
        self.bet_history: List[BetSlip] = []
        self.pending_bets: List[BetSlip] = []
        
        # Статистика
        self.stats = {
            "total_bets": 0,
            "won_bets": 0,
            "lost_bets": 0,
            "total_stake": 0.0,
            "total_profit": 0.0,
            "daily_stake": 0.0,
            "last_bet_time": None
        }
        
        # Драйверы БК (будут инициализированы)
        self.drivers: Dict[str, Any] = {}
        
        # Антидетект
        self.anti_detect_delay = random.uniform(1.0, 3.0)
    
    async def initialize(self):
        """Инициализация движка"""
        logger.info("🎯 Инициализация Auto Betting Engine...")
        
        # Инициализация драйверов БК
        await self._initialize_drivers()
        
        # Сброс дневной статистики
        self._reset_daily_stats()
        
        self.is_active = True
        logger.info("✅ Auto Betting Engine готов к работе")
    
    async def _initialize_drivers(self):
        """Инициализация драйверов букмекеров"""
        from ..drivers import (
            MarathonDriver,
            PinnacleDriver,
            FonbetDriver,
            OlimpDriver
        )
        
        driver_classes = {
            "marathon": MarathonDriver,
            "pinnacle": PinnacleDriver,
            "fonbet": FonbetDriver,
            "olimp": OlimpDriver
        }
        
        for bk_name, driver_class in driver_classes.items():
            try:
                driver = driver_class()
                await driver.initialize()
                self.drivers[bk_name] = driver
                logger.info(f"✅ Драйвер {bk_name} инициализирован")
            except Exception as e:
                logger.error(f"❌ Ошибка инициализации драйвера {bk_name}: {e}")
    
    async def place_fork(self, fork_data: Dict[str, Any]) -> bool:
        """
        Размещение вилки
        
        Args:
            fork_data: Данные вилки из сканера
        
        Returns:
            True если успешно размещено
        """
        if not self.is_active:
            logger.warning("Auto Betting Engine не активен")
            return False
        
        # Проверка лимитов
        if not self._check_limits(fork_data.get("total_profit", 0)):
            return False
        
        # Создание купона
        bet_slip = self._create_fork_slip(fork_data)
        
        # Размещение
        success = await self._place_bet_slip(bet_slip)
        
        if success:
            self.pending_bets.append(bet_slip)
            logger.info(f"✅ Вилка размещена: {bet_slip.id}")
        
        return success
    
    async def place_middle(self, middle_data: Dict[str, Any]) -> bool:
        """
        Размещение коридора
        
        Args:
            middle_data: Данные коридора
        
        Returns:
            True если успешно размещено
        """
        if not self.is_active:
            return False
        
        # Проверка лимитов
        if not self._check_limits(middle_data.get("scenario_double_win", 0)):
            return False
        
        # Создание купона
        bet_slip = self._create_middle_slip(middle_data)
        
        # Размещение обеих ног
        success = await self._place_bet_slip(bet_slip)
        
        if success:
            self.pending_bets.append(bet_slip)
            logger.info(f"✅ Коридор размещён: {bet_slip.id}")
        
        return success
    
    async def place_express(self, express_data: Dict[str, Any]) -> bool:
        """
        Размещение экспресса
        
        Args:
            express_data: Данные экспресса
        
        Returns:
            True если успешно размещено
        """
        if not self.is_active:
            return False
        
        # Проверка лимитов
        if not self._check_limits(express_data.get("guaranteed_profit", 0)):
            return False
        
        # Создание купона
        bet_slip = self._create_express_slip(express_data)
        
        # Размещение
        success = await self._place_bet_slip(bet_slip)
        
        if success:
            self.pending_bets.append(bet_slip)
            logger.info(f"✅ Экспресс размещён: {bet_slip.id}")
        
        return success
    
    async def place_bonus_bet(self, bonus_session: Dict[str, Any]) -> bool:
        """
        Размещение ставки для отыгрыша бонуса
        
        Args:
            bonus_session: Сессия бонуса
        
        Returns:
            True если успешно размещено
        """
        if not self.is_active:
            return False
        
        # Расчет оптимальной ставки
        stake = self._calculate_bonus_stake(bonus_session)
        
        if stake <= 0:
            return False
        
        # Создание купона
        bet_slip = self._create_bonus_slip(bonus_session, stake)
        
        # Размещение
        success = await self._place_bet_slip(bet_slip)
        
        if success:
            self.pending_bets.append(bet_slip)
            logger.info(f"✅ Бонусная ставка размещена: {bet_slip.id}")
        
        return success
    
    def _create_fork_slip(self, fork_data: Dict[str, Any]) -> BetSlip:
        """Создание купона вилки"""
        legs = []
        
        for leg_data in fork_data.get("legs", []):
            leg = BetLeg(
                bookmaker=leg_data["bookmaker"],
                event_id=leg_data.get("event_id", ""),
                sport=fork_data.get("sport", "football"),
                league=fork_data.get("league", ""),
                home_team=fork_data.get("home_team", ""),
                away_team=fork_data.get("away_team", ""),
                market=leg_data.get("market", "1X2"),
                selection=leg_data["selection"],
                odds=leg_data["odds"],
                stake=leg_data.get("stake", 0),
                handicap=leg_data.get("handicap")
            )
            legs.append(leg)
        
        total_stake = sum(leg.stake for leg in legs)
        potential_payout = sum(leg.stake * leg.odds for leg in legs)
        
        return BetSlip(
            id=f"fork_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}",
            bet_type=BetType.FORK,
            legs=legs,
            total_stake=total_stake,
            potential_payout=potential_payout,
            profit_percent=fork_data.get("total_profit", 0)
        )
    
    def _create_middle_slip(self, middle_data: Dict[str, Any]) -> BetSlip:
        """Создание купона коридора"""
        legs = []
        
        # Первая нога (Over)
        leg_a = BetLeg(
            bookmaker=middle_data["leg_a"]["bookmaker"],
            event_id=middle_data["leg_a"].get("event_id", ""),
            sport=middle_data.get("sport", "football"),
            league=middle_data.get("league", ""),
            home_team=middle_data.get("home_team", ""),
            away_team=middle_data.get("away_team", ""),
            market="Total",
            selection="Over",
            odds=middle_data["leg_a"]["odds"],
            stake=middle_data["leg_a"]["stake"],
            handicap=middle_data["leg_a"].get("handicap")
        )
        legs.append(leg_a)
        
        # Вторая нога (Under)
        leg_b = BetLeg(
            bookmaker=middle_data["leg_b"]["bookmaker"],
            event_id=middle_data["leg_b"].get("event_id", ""),
            sport=middle_data.get("sport", "football"),
            league=middle_data.get("league", ""),
            home_team=middle_data.get("home_team", ""),
            away_team=middle_data.get("away_team", ""),
            market="Total",
            selection="Under",
            odds=middle_data["leg_b"]["odds"],
            stake=middle_data["leg_b"]["stake"],
            handicap=middle_data["leg_b"].get("handicap")
        )
        legs.append(leg_b)
        
        total_stake = sum(leg.stake for leg in legs)
        potential_payout = middle_data.get("scenario_double_win", 0)
        
        return BetSlip(
            id=f"middle_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}",
            bet_type=BetType.MIDDLE,
            legs=legs,
            total_stake=total_stake,
            potential_payout=potential_payout,
            profit_percent=middle_data.get("prob_double_win", 0) * 100
        )
    
    def _create_express_slip(self, express_data: Dict[str, Any]) -> BetSlip:
        """Создание купона экспресса"""
        legs = []
        
        for event in express_data.get("events", []):
            leg = BetLeg(
                bookmaker=express_data.get("bookmaker", "marathon"),
                event_id=event.get("event_id", ""),
                sport=event.get("sport", "football"),
                league=event.get("league", ""),
                home_team=event.get("home_team", ""),
                away_team=event.get("away_team", ""),
                market=event.get("market", "1X2"),
                selection=event.get("selection", "1"),
                odds=event.get("odds", 1.5),
                stake=express_data.get("express_stake", 0),
                handicap=event.get("handicap")
            )
            legs.append(leg)
        
        total_stake = express_data.get("express_stake", 0)
        potential_payout = express_data.get("potential_payout", 0)
        
        return BetSlip(
            id=f"express_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}",
            bet_type=BetType.EXPRESS,
            legs=legs,
            total_stake=total_stake,
            potential_payout=potential_payout,
            profit_percent=express_data.get("guaranteed_profit", 0)
        )
    
    def _create_bonus_slip(self, bonus_session: Dict[str, Any], stake: float) -> BetSlip:
        """Создание купона для отыгрыша бонуса"""
        # Выбор случайного события для отыгрыша
        # В реальной реализации здесь будет выбор оптимального события
        
        leg = BetLeg(
            bookmaker=bonus_session.get("bookmaker", "olimp"),
            event_id="",
            sport="football",
            league="",
            home_team="Team A",
            away_team="Team B",
            market="1X2",
            selection="1",
            odds=1.85,
            stake=stake
        )
        
        return BetSlip(
            id=f"bonus_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{random.randint(1000, 9999)}",
            bet_type=BetType.BONUS,
            legs=[leg],
            total_stake=stake,
            potential_payout=stake * leg.odds,
            profit_percent=0
        )
    
    def _check_limits(self, profit_percent: float) -> bool:
        """Проверка лимитов"""
        # Проверка минимальной доходности
        if profit_percent < self.config.min_profit_percent:
            logger.debug(f"Доходность {profit_percent:.2f}% ниже минимума {self.config.min_profit_percent}%")
            return False
        
        # Проверка максимальной доходности
        if profit_percent > self.config.max_profit_percent:
            logger.debug(f"Доходность {profit_percent:.2f}% выше максимума {self.config.max_profit_percent}%")
            return False
        
        # Проверка дневного лимита
        if self.stats["daily_stake"] >= self.config.max_daily_stake:
            logger.warning("Достигнут дневной лимит ставок")
            return False
        
        # Проверка лимита ставок в час
        recent_bets = [
            b for b in self.bet_history
            if b.placed_at and (datetime.utcnow() - b.placed_at).seconds < 3600
        ]
        
        if len(recent_bets) >= self.config.max_bets_per_hour:
            logger.warning("Достигнут лимит ставок в час")
            return False
        
        return True
    
    def _calculate_bonus_stake(self, bonus_session: Dict[str, Any]) -> float:
        """Расчет ставки для отыгрыша бонуса"""
        remaining = bonus_session.get("remaining_turnover", 0)
        current_balance = bonus_session.get("current_balance", 0)
        
        if remaining <= 0 or current_balance <= 0:
            return 0
        
        # Ставка = 10% от остатка или весь остаток если он маленький
        stake = min(remaining * 0.1, current_balance * 0.5)
        
        # Округление до сотен
        stake = round(stake / 100) * 100
        
        return max(100, stake)  # Минимум 100₽
    
    async def _place_bet_slip(self, bet_slip: BetSlip) -> bool:
        """
        Размещение купона
        
        Args:
            bet_slip: Купон для размещения
        
        Returns:
            True если успешно
        """
        try:
            bet_slip.status = BetStatus.PLACING
            
            # Задержка для антидетекта
            if self.config.anti_detect_enabled:
                delay = random.uniform(*self.config.delay_between_bets)
                logger.debug(f"Антидетект задержка: {delay:.1f} сек")
                await asyncio.sleep(delay)
            
            # Размещение каждой ноги
            for leg in bet_slip.legs:
                success = await self._place_leg(leg)
                
                if not success:
                    bet_slip.status = BetStatus.ERROR
                    logger.error(f"❌ Ошибка размещения ноги: {leg.selection}")
                    return False
                
                leg.status = BetStatus.PLACED
                leg.placed_at = datetime.utcnow()
            
            # Обновление статистики
            bet_slip.status = BetStatus.PLACED
            bet_slip.placed_at = datetime.utcnow()
            
            self.stats["total_bets"] += 1
            self.stats["total_stake"] += bet_slip.total_stake
            self.stats["daily_stake"] += bet_slip.total_stake
            self.stats["last_bet_time"] = datetime.utcnow()
            
            self.bet_history.append(bet_slip)
            
            logger.info(f"✅ Купон размещён: {bet_slip.id}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка размещения купона: {e}")
            bet_slip.status = BetStatus.ERROR
            return False
    
    async def _place_leg(self, leg: BetLeg) -> bool:
        """
        Размещение одной ноги
        
        Args:
            leg: Нога для размещения
        
        Returns:
            True если успешно
        """
        driver = self.drivers.get(leg.bookmaker)
        
        if not driver:
            logger.error(f"❌ Драйвер для {leg.bookmaker} не найден")
            return False
        
        try:
            # Авторизация (если нужно)
            if not driver.is_logged_in:
                await driver.login()
            
            # Переход на страницу события
            await driver.navigate_to_event(leg.event_id, leg.sport)
            
            # Выбор рынка
            await driver.select_market(leg.market)
            
            # Выбор исхода
            await driver.select_outcome(leg.selection, leg.handicap)
            
            # Ввод суммы ставки
            await driver.enter_stake(leg.stake)
            
            # Подтверждение ставки
            bet_id = await driver.confirm_bet()
            
            if bet_id:
                leg.bet_id = bet_id
                logger.info(f"✅ Ставка размещена: {leg.bookmaker} {leg.selection} @ {leg.odds}")
                return True
            else:
                logger.error(f"❌ Не удалось разместить ставку: {leg.bookmaker}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Ошибка размещения ноги: {e}")
            return False
    
    def _reset_daily_stats(self):
        """Сброс дневной статистики"""
        self.stats["daily_stake"] = 0.0
    
    async def check_bet_results(self):
        """Проверка результатов ставок"""
        for bet_slip in self.pending_bets[:]:
            if bet_slip.status != BetStatus.PLACED:
                continue
            
            # Проверка каждой ноги
            all_resolved = True
            
            for leg in bet_slip.legs:
                if leg.status == BetStatus.PLACED:
                    # Проверка результата через драйвер
                    driver = self.drivers.get(leg.bookmaker)
                    
                    if driver and leg.bet_id:
                        result = await driver.check_bet_result(leg.bet_id)
                        
                        if result == "won":
                            leg.status = BetStatus.WON
                        elif result == "lost":
                            leg.status = BetStatus.LOST
                        else:
                            all_resolved = False
            
            # Если все ноги разрешены
            if all_resolved:
                # Определение общего результата
                won_legs = sum(1 for leg in bet_slip.legs if leg.status == BetStatus.WON)
                
                if won_legs == len(bet_slip.legs):
                    bet_slip.status = BetStatus.WON
                    bet_slip.actual_profit = bet_slip.potential_payout - bet_slip.total_stake
                    self.stats["won_bets"] += 1
                else:
                    bet_slip.status = BetStatus.LOST
                    bet_slip.actual_profit = -bet_slip.total_stake
                    self.stats["lost_bets"] += 1
                
                self.stats["total_profit"] += bet_slip.actual_profit
                bet_slip.result_at = datetime.utcnow()
                
                # Удаление из ожидающих
                self.pending_bets.remove(bet_slip)
                
                logger.info(f"📊 Результат ставки {bet_slip.id}: {bet_slip.status.value}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики"""
        return {
            **self.stats,
            "is_active": self.is_active,
            "pending_bets": len(self.pending_bets),
            "win_rate": (
                self.stats["won_bets"] / self.stats["total_bets"] * 100
                if self.stats["total_bets"] > 0 else 0
            )
        }
    
    async def stop(self):
        """Остановка движка"""
        self.is_active = False
        
        # Закрытие драйверов
        for driver in self.drivers.values():
            try:
                await driver.close()
            except:
                pass
        
        logger.info("🛑 Auto Betting Engine остановлен")


# Глобальный экземпляр
auto_betting_engine = AutoBettingEngine()