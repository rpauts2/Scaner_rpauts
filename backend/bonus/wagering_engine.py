"""
Bonus Hunt 4.0 — Wagering Conditions Engine
Учет различных условий отыгрыша бонусов
(ординары, экспрессы 2+, экспрессы 3+, мин. кэфы и т.д.)
"""
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger
import random


class BetType(Enum):
    """Тип ставки для отыгрыша"""
    SINGLE = "single"  # Одиночная ставка
    EXPRESS_2 = "express_2"  # Экспресс из 2 событий
    EXPRESS_3 = "express_3"  # Экспресс из 3 событий
    EXPRESS_2_3 = "express_2_3"  # Экспресс 2-3 события
    ANY = "any"  # Любой тип


@dataclass
class WageringConditions:
    """Условия отыгрыша бонуса"""
    bookmaker: str
    bonus_type: str
    
    # Типы ставок
    allowed_bet_types: List[BetType] = field(default_factory=lambda: [BetType.SINGLE])
    
    # Минимальный коэффициент
    min_odds_single: float = 1.5  # Для ординаров
    min_odds_express_event: float = 1.4  # Для каждого события в экспрессе
    min_odds_express_total: float = 2.0  # Общий кэф экспресса
    
    # Вейджер
    wagering_multiplier: float = 5.0  # 5x
    wagering_type: str = "bonus"  # "bonus" (только бонус) или "deposit+bonus"
    
    # Ограничения по рынкам
    allowed_markets: List[str] = field(default_factory=lambda: ["1X2", "Total", "Handicap"])
    restricted_markets: List[str] = field(default_factory=list)
    
    # Ограничения по видам спорта
    allowed_sports: List[str] = field(default_factory=lambda: ["football", "hockey", "tennis"])
    restricted_sports: List[str] = field(default_factory=list)
    
    # Время
    deadline_days: int = 30
    min_time_between_bets: int = 0  # Мин. время между ставками (минуты)
    
    # Максимальные ставки
    max_stake_per_bet: Optional[float] = None  # Макс. ставка на одно событие
    max_winnings: Optional[float] = None  # Макс. выигрыш
    
    # Дополнительные условия
    must_lose_first: bool = False  # Должен сначала проиграть
    min_events_for_express: int = 2  # Мин. событий для экспресса
    max_events_for_express: int = 5  # Макс. событий для экспресса
    
    def is_bet_valid(
        self,
        bet_type: BetType,
        odds: float,
        events_count: int = 1,
        market: str = "1X2",
        sport: str = "football"
    ) -> Tuple[bool, str]:
        """
        Проверка валидности ставки для отыгрыша
        
        Returns:
            (valid, error_message)
        """
        # Проверка типа ставки
        if bet_type not in self.allowed_bet_types and BetType.ANY not in self.allowed_bet_types:
            return False, f"Тип ставки {bet_type.value} запрещен"
        
        # Проверка рынка
        if market in self.restricted_markets:
            return False, f"Рынок {market} запрещен"
        
        if market not in self.allowed_markets and self.allowed_markets:
            return False, f"Рынок {market} не разрешен"
        
        # Проверка вида спорта
        if sport in self.restricted_sports:
            return False, f"Вид спорта {sport} запрещен"
        
        # Проверка кэфов для ординаров
        if bet_type == BetType.SINGLE:
            if odds < self.min_odds_single:
                return False, f"Кэф {odds:.2f} ниже минимума {self.min_odds_single}"
        
        # Проверка кэфов для экспрессов
        elif bet_type in [BetType.EXPRESS_2, BetType.EXPRESS_3, BetType.EXPRESS_2_3]:
            # Проверка количества событий
            if bet_type == BetType.EXPRESS_2 and events_count < 2:
                return False, "Нужно минимум 2 события"
            
            if bet_type == BetType.EXPRESS_3 and events_count < 3:
                return False, "Нужно минимум 3 события"
            
            if events_count < self.min_events_for_express:
                return False, f"Нужно минимум {self.min_events_for_express} событий"
            
            if events_count > self.max_events_for_express:
                return False, f"Максимум {self.max_events_for_express} событий"
        
        return True, "OK"


class WageringConditionsDatabase:
    """
    База данных условий отыгрыша всех БК
    """
    
    CONDITIONS = {
        "olimp": {
            "welcome": WageringConditions(
                bookmaker="olimp",
                bonus_type="welcome",
                allowed_bet_types=[BetType.SINGLE],
                min_odds_single=1.5,
                wagering_multiplier=1.0,  # 1x - просто поставить
                deadline_days=10,
                allowed_markets=["1X2", "Total", "Handicap"],
                max_stake_per_bet=None  # Нет лимита
            ),
            "freebet": WageringConditions(
                bookmaker="olimp",
                bonus_type="freebet",
                allowed_bet_types=[BetType.EXPRESS_3],
                min_odds_express_event=1.5,
                min_odds_express_total=3.0,
                wagering_multiplier=1.0,
                deadline_days=7,
                min_events_for_express=3,
                max_events_for_express=10
            )
        },
        
        "marathon": {
            "welcome": WageringConditions(
                bookmaker="marathon",
                bonus_type="welcome",
                allowed_bet_types=[BetType.EXPRESS_2],
                min_odds_express_event=1.5,
                min_odds_express_total=2.0,
                wagering_multiplier=5.0,
                wagering_type="bonus",
                deadline_days=30,
                min_events_for_express=2,
                max_events_for_express=5,
                restricted_markets=["Asian Handicap", "Correct Score"]
            )
        },
        
        "fonbet": {
            "welcome": WageringConditions(
                bookmaker="fonbet",
                bonus_type="welcome",
                allowed_bet_types=[BetType.EXPRESS_2_3],
                min_odds_express_event=1.6,
                min_odds_express_total=2.5,
                wagering_multiplier=6.0,
                wagering_type="deposit+bonus",
                deadline_days=30,
                min_events_for_express=2,
                max_events_for_express=3,
                allowed_markets=["1X2", "Total"]
            )
        },
        
        "1xbet": {
            "welcome": WageringConditions(
                bookmaker="1xbet",
                bonus_type="welcome",
                allowed_bet_types=[BetType.EXPRESS_3],
                min_odds_express_event=1.4,
                min_odds_express_total=2.0,
                wagering_multiplier=5.0,
                wagering_type="bonus",
                deadline_days=30,
                min_events_for_express=3,
                max_events_for_express=10,
                restricted_markets=["Asian Handicap"]
            )
        },
        
        "betwinner": {
            "welcome": WageringConditions(
                bookmaker="betwinner",
                bonus_type="welcome",
                allowed_bet_types=[BetType.EXPRESS_3],
                min_odds_express_event=1.4,
                min_odds_express_total=2.0,
                wagering_multiplier=5.0,
                wagering_type="bonus",
                deadline_days=30,
                min_events_for_express=3,
                max_events_for_express=10
            )
        },
        
        "pinnacle": {
            "deposit": WageringConditions(
                bookmaker="pinnacle",
                bonus_type="deposit",
                allowed_bet_types=[BetType.ANY],
                min_odds_single=1.4,
                wagering_multiplier=3.0,
                wagering_type="deposit+bonus",
                deadline_days=14,
                allowed_markets=["1X2", "Total", "Handicap", "Moneyline"]
            )
        },
        
        "vkbet": {
            "welcome": WageringConditions(
                bookmaker="vkbet",
                bonus_type="welcome",
                allowed_bet_types=[BetType.SINGLE],
                min_odds_single=1.5,
                wagering_multiplier=1.0,
                deadline_days=7,
                allowed_markets=["1X2"]
            )
        },
        
        "betboom": {
            "welcome": WageringConditions(
                bookmaker="betboom",
                bonus_type="welcome",
                allowed_bet_types=[BetType.EXPRESS_2],
                min_odds_express_event=1.5,
                min_odds_express_total=2.0,
                wagering_multiplier=4.0,
                wagering_type="bonus",
                deadline_days=30,
                min_events_for_express=2,
                max_events_for_express=5
            )
        }
    }
    
    @classmethod
    def get_conditions(cls, bookmaker: str, bonus_type: str) -> Optional[WageringConditions]:
        """Получение условий отыгрыша"""
        return cls.CONDITIONS.get(bookmaker, {}).get(bonus_type)
    
    @classmethod
    def get_all_conditions(cls) -> Dict[str, Dict[str, WageringConditions]]:
        """Получение всех условий"""
        return cls.CONDITIONS


class WageringCalculator:
    """
    Калькулятор отыгрыша с учетом условий
    """
    
    def __init__(self, conditions: WageringConditions):
        self.conditions = conditions
    
    def calculate_required_turnover(
        self,
        bonus_amount: float,
        deposit_amount: float = 0
    ) -> float:
        """
        Расчет необходимого оборота для отыгрыша
        
        Args:
            bonus_amount: Сумма бонуса
            deposit_amount: Сумма депозита (если вейджер от deposit+bonus)
        
        Returns:
            Необходимый оборот
        """
        if self.conditions.wagering_type == "bonus":
            base = bonus_amount
        else:  # deposit+bonus
            base = bonus_amount + deposit_amount
        
        return base * self.conditions.wagering_multiplier
    
    def calculate_optimal_stake(
        self,
        bankroll: float,
        bet_type: BetType,
        target_turnover: float,
        remaining_turnover: float
    ) -> float:
        """
        Расчет оптимальной ставки
        
        Args:
            bankroll: Текущий банк
            bet_type: Тип ставки
            target_turnover: Целевой оборот
            remaining_turnover: Оставшийся оборот
        
        Returns:
            Оптимальная сумма ставки
        """
        # Базовая ставка: 5-10% от банка
        base_stake = bankroll * 0.05
        
        # Если нужно добить оборот
        if remaining_turnover > 0:
            # Не ставим больше чем нужно для отыгрыша
            max_stake = remaining_turnover / self._get_expected_turnover_multiplier(bet_type)
            base_stake = min(base_stake, max_stake)
        
        # Проверка лимитов
        if self.conditions.max_stake_per_bet:
            base_stake = min(base_stake, self.conditions.max_stake_per_bet)
        
        return round(base_stake / 100) * 100  # Округление до сотен
    
    def _get_expected_turnover_multiplier(self, bet_type: BetType) -> float:
        """Ожидаемый множитель оборота для типа ставки"""
        if bet_type == BetType.SINGLE:
            return 1.0  # Ординар дает 1x оборота
        elif bet_type == BetType.EXPRESS_2:
            return 2.0  # Экспресс из 2 событий
        elif bet_type == BetType.EXPRESS_3:
            return 3.0  # Экспресс из 3 событий
        return 1.0
    
    def generate_valid_bet(
        self,
        bet_type: BetType,
        available_events: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """
        Генерация валидной ставки для отыгрыша
        
        Args:
            bet_type: Тип ставки
            available_events: Доступные события
        
        Returns:
            Конфигурация ставки или None
        """
        if bet_type == BetType.SINGLE:
            return self._generate_single_bet(available_events)
        elif bet_type in [BetType.EXPRESS_2, BetType.EXPRESS_3, BetType.EXPRESS_2_3]:
            events_needed = self.conditions.min_events_for_express
            if bet_type == BetType.EXPRESS_3:
                events_needed = 3
            return self._generate_express_bet(available_events, events_needed)
        
        return None
    
    def _generate_single_bet(
        self,
        available_events: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        """Генерация ординара"""
        # Фильтрация событий с подходящим кэфом
        valid_events = []
        
        for event in available_events:
            for odd in event.get("odds", []):
                if odd["value"] >= self.conditions.min_odds_single:
                    if odd["market"] in self.conditions.allowed_markets:
                        valid_events.append({
                            "event": event,
                            "odd": odd
                        })
        
        if not valid_events:
            return None
        
        # Выбор случайного подходящего события
        selected = random.choice(valid_events)
        
        return {
            "bet_type": "single",
            "event": selected["event"],
            "market": selected["odd"]["market"],
            "selection": selected["odd"]["selection"],
            "odds": selected["odd"]["value"],
            "is_valid": True
        }
    
    def _generate_express_bet(
        self,
        available_events: List[Dict[str, Any]],
        events_needed: int
    ) -> Optional[Dict[str, Any]]:
        """Генерация экспресса"""
        # Фильтрация событий с подходящим кэфом для экспресса
        valid_events = []
        
        for event in available_events:
            for odd in event.get("odds", []):
                if odd["value"] >= self.conditions.min_odds_express_event:
                    if odd["market"] in self.conditions.allowed_markets:
                        if event["sport"] in self.conditions.allowed_sports:
                            valid_events.append({
                                "event": event,
                                "odd": odd
                            })
        
        if len(valid_events) < events_needed:
            return None
        
        # Выбор случайных событий (без повторений)
        selected = random.sample(valid_events, events_needed)
        
        # Расчет общего кэфа
        total_odds = 1.0
        for s in selected:
            total_odds *= s["odd"]["value"]
        
        # Проверка общего кэфа
        if total_odds < self.conditions.min_odds_express_total:
            return None
        
        return {
            "bet_type": "express",
            "events": [s["event"] for s in selected],
            "selections": [s["odd"]["selection"] for s in selected],
            "markets": [s["odd"]["market"] for s in selected],
            "odds": [s["odd"]["value"] for s in selected],
            "total_odds": total_odds,
            "is_valid": True
        }
    
    def estimate_time_to_complete(
        self,
        required_turnover: float,
        avg_stake: float,
        bets_per_day: int = 5
    ) -> Dict[str, Any]:
        """
        Оценка времени до завершения отыгрыша
        
        Returns:
            {days, hours, bets_needed}
        """
        bets_needed = int(required_turnover / avg_stake)
        days = bets_needed / bets_per_day
        hours = days * 24
        
        return {
            "bets_needed": bets_needed,
            "days": round(days, 1),
            "hours": round(hours, 1),
            "bets_per_day": bets_per_day
        }


class WageringSimulator:
    """
    Симулятор отыгрыша бонуса
    """
    
    def __init__(self, conditions: WageringConditions):
        self.conditions = conditions
        self.calculator = WageringCalculator(conditions)
    
    def simulate(
        self,
        bonus_amount: float,
        deposit_amount: float,
        bankroll: float,
        simulations: int = 1000
    ) -> Dict[str, Any]:
        """
        Симуляция отыгрыша (1000 итераций)
        
        Args:
            bonus_amount: Сумма бонуса
            deposit_amount: Сумма депозита
            bankroll: Стартовый банк
            simulations: Количество симуляций
        
        Returns:
            Статистика симуляции
        """
        required_turnover = self.calculator.calculate_required_turnover(
            bonus_amount, deposit_amount
        )
        
        results = []
        
        for _ in range(simulations):
            result = self._single_simulation(
                bonus_amount, deposit_amount, bankroll, required_turnover
            )
            results.append(result)
        
        # Агрегация результатов
        success_count = sum(1 for r in results if r["success"])
        
        return {
            "success_rate": success_count / simulations,
            "avg_profit": sum(r["profit"] for r in results) / simulations,
            "median_profit": sorted(r["profit"] for r in results)[len(results)//2],
            "min_profit": min(r["profit"] for r in results),
            "max_profit": max(r["profit"] for r in results),
            "avg_days": sum(r["days"] for r in results) / simulations,
            "avg_bets": sum(r["bets"] for r in results) / simulations,
            "required_turnover": required_turnover,
            "conditions_summary": self._get_conditions_summary()
        }
    
    def _single_simulation(
        self,
        bonus_amount: float,
        deposit_amount: float,
        bankroll: float,
        required_turnover: float
    ) -> Dict[str, Any]:
        """Одна симуляция отыгрыша"""
        current_bankroll = bankroll
        remaining_turnover = required_turnover
        bets_count = 0
        days = 0
        
        # Определение типа ставки из условий
        bet_type = self.conditions.allowed_bet_types[0] if self.conditions.allowed_bet_types else BetType.SINGLE
        
        while remaining_turnover > 0 and current_bankroll > 0:
            # Расчет ставки
            stake = self.calculator.calculate_optimal_stake(
                current_bankroll, bet_type, required_turnover, remaining_turnover
            )
            
            if stake <= 0 or stake > current_bankroll:
                # Недостаточно банка
                return {
                    "success": False,
                    "profit": current_bankroll - bankroll,
                    "days": days,
                    "bets": bets_count
                }
            
            # Симуляция результата ставки (50% win rate для простоты)
            is_win = random.random() < 0.5
            
            if is_win:
                # Расчет выигрыша в зависимости от типа ставки
                if bet_type == BetType.SINGLE:
                    odds = self.conditions.min_odds_single + random.uniform(0.1, 0.5)
                else:
                    odds = self.conditions.min_odds_express_total + random.uniform(0.5, 2.0)
                
                winnings = stake * odds
                current_bankroll += winnings - stake
            else:
                current_bankroll -= stake
            
            # Обновление оборота
            remaining_turnover -= stake
            bets_count += 1
            
            # Каждый 5 ставок = 1 день
            if bets_count % 5 == 0:
                days += 1
        
        return {
            "success": current_bankroll > 0,
            "profit": current_bankroll - bankroll,
            "days": days,
            "bets": bets_count
        }
    
    def _get_conditions_summary(self) -> str:
        """Краткое описание условий"""
        bet_types = ", ".join(bt.value for bt in self.conditions.allowed_bet_types)
        
        return (
            f"Типы: {bet_types} | "
            f"Вейджер: {self.conditions.wagering_multiplier}x | "
            f"Мин. кэф: {self.conditions.min_odds_single} | "
            f"Дней: {self.conditions.deadline_days}"
        )


# Глобальные объекты
conditions_db = WageringConditionsDatabase()
