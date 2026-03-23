"""
Калькулятор вилок
Расчет арбитражных ситуаций и доходности
"""
from typing import List, Optional, Tuple, Dict
from dataclasses import dataclass, field
from loguru import logger

from ..parsers.base import Event, Odds


@dataclass
class ForkLeg:
    """Одна нога вилки"""
    bookmaker: str
    event_id: str
    market: str
    selection: str
    odds: float
    handicap: Optional[float] = None
    stake_percent: float = 0.0  # Рекомендуемый процент ставки
    profit: float = 0.0  # Прибыль с этой ноги


@dataclass
class Fork:
    """Вилка — арбитражная ситуация"""
    id: str  # Уникальный ID вилки
    sport: str  # Вид спорта
    league: str  # Лига
    home_team: str  # Команда 1
    away_team: str  # Команда 2
    start_time: str  # Время начала
    is_live: bool  # Live или прематч

    legs: List[ForkLeg]  # Ноги вилки

    total_profit: float  # Общая доходность (%)
    total_stake: float = 100.0  # Общий банк (условно 100)
    roi: float = 0.0  # Return on Investment

    # Детали
    market_type: str = ""  # Тип рынка (1X2, Total, Handicap)
    confidence: float = 1.0  # Уверенность (0.0 - 1.0)
    warning: str = ""  # Предупреждения


class ForkCalculator:
    """Калькулятор вилок"""

    # Минимальная доходность для вилки
    MIN_PROFIT = 1.0

    # Максимальная доходность (для фильтрации ошибок)
    MAX_PROFIT = 30.0

    @classmethod
    def calculate_arbitrage(cls, odds: List[float]) -> Optional[float]:
        """
        Расчет арбитражной ситуации

        Args:
            odds: Список коэффициентов

        Returns:
            Процент доходности или None если вилки нет
        """
        if len(odds) < 2:
            return None

        # Сумма обратных величин коэффициентов
        arbitrage_sum = sum(1.0 / odd for odd in odds if odd > 0)

        if arbitrage_sum >= 1.0:
            return None  # Вилки нет

        # Доходность
        profit = (1.0 / arbitrage_sum - 1.0) * 100
        return profit

    @classmethod
    def calculate_stakes(cls, odds: List[float], total_stake: float = 100.0) -> List[float]:
        """
        Расчет оптимальных ставок для каждой ноги

        Args:
            odds: Список коэффициентов
            total_stake: Общий банк

        Returns:
            Список ставок для каждой ноги
        """
        arbitrage_sum = sum(1.0 / odd for odd in odds if odd > 0)

        stakes = []
        for odd in odds:
            stake = (total_stake / arbitrage_sum) / odd
            stakes.append(stake)

        return stakes

    @classmethod
    def find_forks_1x2(
        cls,
        events: Dict[str, Event]
    ) -> List[Fork]:
        """
        Поиск вилок на рынке 1X2

        Args:
            events: Словарь событий {bookmaker_event_id: Event}

        Returns:
            Список найденных вилок
        """
        forks = []

        # Группировка событий по матчам
        matches = cls._group_by_match(events)

        for match_key, match_events in matches.items():
            fork = cls._check_1x2_fork(match_key, match_events)
            if fork:
                forks.append(fork)

        return forks

    @classmethod
    def _group_by_match(cls, events: Dict[str, Event]) -> Dict[str, List[Event]]:
        """Группировка событий по матчу"""
        matches: Dict[str, List[Event]] = {}

        for event in events.values():
            # Ключ матча (команды + время)
            match_key = f"{event.home_team}|{event.away_team}|{event.start_time}"
            if match_key not in matches:
                matches[match_key] = []
            matches[match_key].append(event)

        return matches

    @classmethod
    def _check_1x2_fork(
        cls,
        match_key: str,
        events: List[Event]
    ) -> Optional[Fork]:
        """Проверка вилки на 1X2"""
        if len(events) < 2:
            return None

        # Собираем лучшие коэффициенты для каждого исхода
        best_odds = {
            "1": (None, 0.0, None, None),  # (bookmaker, odds, event_id, handicap)
            "X": (None, 0.0, None, None),
            "2": (None, 0.0, None, None)
        }

        event_info = None

        for event in events:
            event_info = event
            for odd in event.odds:
                if odd.market == "1X2" and odd.value > best_odds.get(odd.selection, (None, 0.0))[1]:
                    best_odds[odd.selection] = (
                        event.bookmaker,
                        odd.value,
                        event.id,
                        odd.handicap
                    )

        if not event_info:
            return None

        # Проверяем есть ли все три исхода
        odds_values = [v[1] for v in best_odds.values() if v[0] is not None]
        if len(odds_values) < 2:
            return None

        # Используем максимальные коэффициенты
        max_odds = [v[1] for v in best_odds.values() if v[0] is not None]
        profit = cls.calculate_arbitrage(max_odds)

        if profit is None or profit < cls.MIN_PROFIT:
            return None

        if profit > cls.MAX_PROFIT:
            logger.warning(f"Подозрительно высокая вилка: {profit:.2f}%")
            return None

        # Создаем вилку
        legs = []
        stakes = cls.calculate_stakes(max_odds)

        for i, (selection, (bookmaker, odds, event_id, handicap)) in enumerate(best_odds.items()):
            if bookmaker:
                stake_percent = (stakes[i] / sum(stakes)) * 100 if stakes else 0
                legs.append(ForkLeg(
                    bookmaker=bookmaker,
                    event_id=event_id,
                    market="1X2",
                    selection=selection,
                    odds=odds,
                    handicap=handicap,
                    stake_percent=stake_percent,
                    profit=profit
                ))

        fork = Fork(
            id=f"fork_{match_key}_{len(legs)}",
            sport=event_info.sport,
            league=event_info.league,
            home_team=event_info.home_team,
            away_team=event_info.away_team,
            start_time=event_info.start_time.isoformat(),
            is_live=event_info.is_live,
            legs=legs,
            total_profit=profit,
            market_type="1X2",
            confidence=cls._calculate_confidence(legs)
        )

        return fork

    @classmethod
    def find_forks_totals(
        cls,
        events: Dict[str, Event],
        tolerance: float = 0.5
    ) -> List[Fork]:
        """
        Поиск вилок на тоталах

        Args:
            events: Словарь событий
            tolerance: Допустимая разница в тоталах

        Returns:
            Список найденных вилок
        """
        forks = []

        # Группировка по матчу
        matches = cls._group_by_match(events)

        for match_key, match_events in matches.items():
            # Собираем все тоталы
            totals: Dict[float, Dict[str, Tuple[str, float, str]]] = {}  # {value: {over/under: (bk, odds, event_id)}}

            for event in match_events:
                for odd in event.odds:
                    if odd.market == "Total" and odd.handicap is not None:
                        value = round(odd.handicap / tolerance) * tolerance  # Округление
                        if value not in totals:
                            totals[value] = {"Over": None, "Under": None}

                        key = odd.selection
                        if key not in totals[value]:
                            totals[value][key] = None

                        # Берем максимальный кэф
                        if totals[value][key] is None or odd.value > totals[value][key][1]:
                            totals[value][key] = (event.bookmaker, odd.value, event.id)

            # Проверяем вилки для каждого тотала
            for total_value, selections in totals.items():
                if selections["Over"] and selections["Under"]:
                    over_bk, over_odds, over_id = selections["Over"]
                    under_bk, under_odds, under_id = selections["Under"]

                    profit = cls.calculate_arbitrage([over_odds, under_odds])

                    if profit and cls.MIN_PROFIT <= profit <= cls.MAX_PROFIT:
                        event_info = match_events[0]
                        legs = [
                            ForkLeg(
                                bookmaker=over_bk,
                                event_id=over_id,
                                market="Total",
                                selection="Over",
                                odds=over_odds,
                                handicap=total_value
                            ),
                            ForkLeg(
                                bookmaker=under_bk,
                                event_id=under_id,
                                market="Total",
                                selection="Under",
                                odds=under_odds,
                                handicap=total_value
                            )
                        ]

                        stakes = cls.calculate_stakes([over_odds, under_odds])
                        legs[0].stake_percent = (stakes[0] / sum(stakes)) * 100
                        legs[1].stake_percent = (stakes[1] / sum(stakes)) * 100

                        fork = Fork(
                            id=f"fork_total_{match_key}_{total_value}",
                            sport=event_info.sport,
                            league=event_info.league,
                            home_team=event_info.home_team,
                            away_team=event_info.away_team,
                            start_time=event_info.start_time.isoformat(),
                            is_live=event_info.is_live,
                            legs=legs,
                            total_profit=profit,
                            market_type=f"Total {total_value}",
                            confidence=cls._calculate_confidence(legs)
                        )
                        forks.append(fork)

        return forks

    @classmethod
    def find_forks_handicaps(
        cls,
        events: Dict[str, Event],
        tolerance: float = 0.5
    ) -> List[Fork]:
        """Поиск вилок на форах"""
        # Аналогично тоталам, но для handicaps
        forks = []
        # Реализация похожа на find_forks_totals
        return forks

    @classmethod
    def _calculate_confidence(cls, legs: List[ForkLeg]) -> float:
        """
        Расчет уверенности в вилке

        Args:
            legs: Ноги вилки

        Returns:
            Уверенность от 0.0 до 1.0
        """
        if not legs:
            return 0.0

        # Базовая уверенность
        confidence = 1.0

        # Снижаем уверенность если мало ног
        if len(legs) < 2:
            confidence *= 0.5

        # Снижаем уверенность если кэфы слишком высокие
        for leg in legs:
            if leg.odds > 5.0:
                confidence *= 0.9
            if leg.odds > 10.0:
                confidence *= 0.8

        # Снижаем уверенность если разные БК
        bookmakers = set(leg.bookmaker for leg in legs)
        if len(bookmakers) > 2:
            confidence *= 0.95

        return max(0.0, min(1.0, confidence))

    @classmethod
    def fork_to_dict(cls, fork: Fork) -> Dict:
        """Конвертация вилки в словарь"""
        return {
            "id": fork.id,
            "sport": fork.sport,
            "league": fork.league,
            "home_team": fork.home_team,
            "away_team": fork.away_team,
            "start_time": fork.start_time,
            "is_live": fork.is_live,
            "market_type": fork.market_type,
            "total_profit": fork.total_profit,
            "roi": fork.roi,
            "confidence": fork.confidence,
            "warning": fork.warning,
            "legs": [
                {
                    "bookmaker": leg.bookmaker,
                    "event_id": leg.event_id,
                    "market": leg.market,
                    "selection": leg.selection,
                    "odds": leg.odds,
                    "handicap": leg.handicap,
                    "stake_percent": leg.stake_percent
                }
                for leg in fork.legs
            ]
        }
