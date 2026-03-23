"""
Advanced Fork Filters
Продвинутые фильтры для вилок
"""
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class ForkFilter:
    """Фильтр для вилок"""
    sport: Optional[str] = None
    min_profit: float = 1.0
    max_profit: float = 20.0
    bookmakers: Optional[List[str]] = None
    market_type: Optional[str] = None
    is_live: bool = False
    min_odds: float = 1.01
    max_odds: float = 100.0
    time_from: Optional[datetime] = None
    time_to: Optional[datetime] = None


class ForkFilterEngine:
    """Движок фильтрации вилок"""

    def __init__(self):
        self.filters: List[ForkFilter] = []

    def add_filter(self, filter: ForkFilter):
        """Добавление фильтра"""
        self.filters.append(filter)

    def clear_filters(self):
        """Очистка фильтров"""
        self.filters.clear()

    def apply_filters(self, forks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Применение всех фильтров"""
        filtered = forks

        for filter in self.filters:
            filtered = self._apply_filter(filtered, filter)

        return filtered

    def _apply_filter(self, forks: List[Dict], filter: ForkFilter) -> List[Dict]:
        """Применение одного фильтра"""
        result = []

        for fork in forks:
            if self._matches_filter(fork, filter):
                result.append(fork)

        return result

    def _matches_filter(self, fork: Dict, filter: ForkFilter) -> bool:
        """Проверка соответствия фильтру"""
        # Спорт
        if filter.sport and filter.sport != "Все":
            if fork.get("sport", "").lower() != filter.sport.lower():
                return False

        # Прибыль
        profit = fork.get("total_profit", 0)
        if profit < filter.min_profit or profit > filter.max_profit:
            return False

        # Букмекеры
        if filter.bookmakers and filter.bookmakers != ["Все"]:
            leg_bks = [leg.get("bookmaker", "") for leg in fork.get("legs", [])]
            if not any(bk in leg_bks for bk in filter.bookmakers):
                return False

        # Рынок
        if filter.market_type:
            if fork.get("market_type", "") != filter.market_type:
                return False

        # LIVE/Prematch
        if fork.get("is_live", False) != filter.is_live:
            return False

        # Коэффициенты
        for leg in fork.get("legs", []):
            odds = leg.get("odds", 0)
            if odds < filter.min_odds or odds > filter.max_odds:
                return False

        # Время
        if filter.time_from or filter.time_to:
            fork_time = fork.get("start_time", "")
            if fork_time:
                try:
                    fork_datetime = datetime.fromisoformat(fork_time)
                    if filter.time_from and fork_datetime < filter.time_from:
                        return False
                    if filter.time_to and fork_datetime > filter.time_to:
                        return False
                except:
                    pass

        return True

    def search(self, forks: List[Dict], query: str) -> List[Dict]:
        """Поиск по строке"""
        if not query:
            return forks

        query_lower = query.lower()
        result = []

        for fork in forks:
            # Поиск по командам
            home = fork.get("home_team", "").lower()
            away = fork.get("away_team", "").lower()
            league = fork.get("league", "").lower()

            if query_lower in home or query_lower in away or query_lower in league:
                result.append(fork)

        return result

    def sort(self, forks: List[Dict], by: str = "profit", reverse: bool = True) -> List[Dict]:
        """Сортировка вилок"""
        if by == "profit":
            return sorted(forks, key=lambda x: x.get("total_profit", 0), reverse=reverse)
        elif by == "time":
            return sorted(forks, key=lambda x: x.get("start_time", ""), reverse=reverse)
        elif by == "confidence":
            return sorted(forks, key=lambda x: x.get("confidence", 0), reverse=reverse)
        else:
            return forks


# Глобальный движок
filter_engine = ForkFilterEngine()
