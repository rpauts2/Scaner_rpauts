"""
Middles Finder Module
Поиск «золотых коридоров» — ситуаций с двойным выигрышем
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from loguru import logger


@dataclass
class Middle:
    """Коридор — ситуация с потенциальным двойным выигрышем"""
    id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    start_time: str
    is_live: bool
    
    # Тип коридора
    middle_type: str  # "totals", "handicaps", "asian_totals"
    
    # Ноги
    leg_a: Dict[str, Any]  # Первая ставка (например, ТБ 2.5)
    leg_b: Dict[str, Any]  # Вторая ставка (например, ТМ 3.5)
    
    # Параметры коридора
    gap_start: float  # Начало коридора (2.5)
    gap_end: float    # Конец коридора (3.5)
    gap_size: float   # Размер коридора (1.0)
    
    # Финансы
    stake_a: float     # Ставка на первую ногу
    stake_b: float     # Ставка на вторую ногу
    total_stake: float
    
    # Сценарии
    scenario_double_win: float   # Выигрыш обеих ставок (коридор попал)
    scenario_single_win: float   # Выигрыш одной ставки
    scenario_loss: float         # Проигрыш обеих (коридор не попал)
    
    # Вероятности
    prob_double_win: float       # Вероятность попадания в коридор
    prob_single_win: float       # Вероятность выигрыша одной ставки
    prob_loss: float             # Вероятность проигрыша
    
    # Метки
    confidence: float = 1.0
    warning: str = ""


class MiddlesFinder:
    """
    Поиск коридоров (Middles)
    
    В отличие от вилок, коридоры дают:
    - Двойной выигрыш при попадании в «окно»
    - Возврат или небольшой профит при других исходах
    - Меньше внимания от БК (выглядит как обычные ставки на тоталы)
    """
    
    # Минимальный размер коридора (в очках/голах)
    MIN_GAP_SIZE = 0.5
    
    # Максимальный размер коридора
    MAX_GAP_SIZE = 2.0
    
    # Минимальная вероятность попадания в коридор
    MIN_PROB_DOUBLE_WIN = 0.15  # 15%
    
    # Максимальный допустимый убыток при непопадании
    MAX_LOSS_PERCENT = 5.0  # 5%
    
    @classmethod
    def find_middles_totals(
        cls,
        events_a: List[Dict],
        events_b: List[Dict],
        tolerance: float = 0.5
    ) -> List[Middle]:
        """
        Поиск коридоров на тоталах
        
        Args:
            events_a: События первой БК
            events_b: События второй БК
            tolerance: Допустимая разница в тоталах
        
        Returns:
            Список найденных коридоров
        """
        middles = []
        
        # Группировка событий по матчу
        matches = cls._group_by_match(events_a + events_b)
        
        for match_key, match_events in matches.items():
            if len(match_events) < 2:
                continue
            
            # Собираем все тоталы
            totals_over = []  # (value, odds, bookmaker, event_id)
            totals_under = []
            
            for event in match_events:
                for odd in event.get("odds", []):
                    if odd.get("market") == "Total" and odd.get("handicap"):
                        value = odd["handicap"]
                        odds = odd["value"]
                        bk = event["bookmaker"]
                        event_id = event["id"]
                        
                        if odd.get("selection") == "Over":
                            totals_over.append((value, odds, bk, event_id))
                        elif odd.get("selection") == "Under":
                            totals_under.append((value, odds, bk, event_id))
            
            # Поиск коридоров
            for over_val, over_odds, over_bk, over_id in totals_over:
                for under_val, under_odds, under_bk, under_id in totals_under:
                    # Проверка: разные БК
                    if over_bk == under_bk:
                        continue
                    
                    # Проверка: коридор (Over < Under)
                    gap = under_val - over_val
                    
                    if cls.MIN_GAP_SIZE <= gap <= cls.MAX_GAP_SIZE:
                        middle = cls._create_middle_totals(
                            match_key, match_events[0],
                            over_val, over_odds, over_bk, over_id,
                            under_val, under_odds, under_bk, under_id,
                            gap
                        )
                        if middle:
                            middles.append(middle)
        
        return middles
    
    @classmethod
    def find_middles_handicaps(
        cls,
        events_a: List[Dict],
        events_b: List[Dict]
    ) -> List[Middle]:
        """Поиск коридоров на форах"""
        middles = []
        
        # Аналогично тоталам, но для handicaps
        # Реализация по той же логике
        
        return middles
    
    @classmethod
    def find_asian_totals_middles(
        cls,
        events: List[Dict]
    ) -> List[Middle]:
        """
        Поиск коридоров на азиатских тоталах
        
        Азиатские тоталы дают естественные коридоры:
        - ТБ 2.0 + ТМ 2.5 = коридор 2.5 (при 2 голах — возврат + выигрыш)
        - ТБ 2.5 + ТМ 3.0 = коридор 3.0 (при 3 голах — возврат + выигрыш)
        """
        middles = []
        
        # Группировка по матчу
        matches = cls._group_by_match(events)
        
        for match_key, match_events in matches.items():
            if len(match_events) < 2:
                continue
            
            # Собираем азиатские тоталы
            asian_totals = []
            
            for event in match_events:
                for odd in event.get("odds", []):
                    if odd.get("market") == "Asian Total":
                        asian_totals.append(odd)
            
            # Поиск коридоров среди азиатских тоталов
            # Логика аналогична обычным тоталам
            
        return middles
    
    @classmethod
    def _create_middle_totals(
        cls,
        match_key: str,
        event: Dict,
        over_val: float,
        over_odds: float,
        over_bk: str,
        over_id: str,
        under_val: float,
        under_odds: float,
        under_bk: str,
        under_id: str,
        gap: float
    ) -> Optional[Middle]:
        """Создание объекта коридора"""
        
        # Расчет сценариев
        # Пример: ТБ 2.5 @ 2.10 + ТМ 3.5 @ 2.05
        
        # Нормализованные коэффициенты
        odds_a = over_odds
        odds_b = under_odds
        
        # Расчет суммы инверсий
        arbitrage_sum = (1 / odds_a) + (1 / odds_b)
        
        # Гарантированный профит (если коридор не попал)
        if arbitrage_sum >= 1.0:
            # Нет гарантии, но есть шанс на двойной выигрыш
            guaranteed_loss = (arbitrage_sum - 1.0) * 100
            
            if guaranteed_loss > cls.MAX_LOSS_PERCENT:
                return None  # Слишком большой риск
        else:
            # Есть гарантия профита
            guaranteed_profit = (1 - arbitrage_sum) * 100
        
        # Расчет ставок
        total_stake = 1000  # Условно 1000₽
        stake_a = total_stake / 2
        stake_b = total_stake / 2
        
        # Сценарии
        # 1. Двойной выигрыш (коридор попал: 3 гола для ТБ 2.5 + ТМ 3.5)
        double_win = (stake_a * odds_a) + (stake_b * odds_b) - total_stake
        
        # 2. Выигрыш одной ставки (0-2 гола или 4+ гола)
        single_win_a = stake_a * odds_a - total_stake  # Выиграла первая
        single_win_b = stake_b * odds_b - total_stake  # Выиграла вторая
        
        # 3. Проигрыш обеих (невозможен при правильном коридоре)
        loss = -total_stake
        
        # Вероятности (на основе статистики)
        # Для футбола: среднее количество голов ≈ 2.5-2.7
        prob_double = cls._calc_prob_gap(over_val, under_val, sport=event.get("sport", "football"))
        prob_single = 1.0 - prob_double
        
        # Создание объекта
        middle = Middle(
            id=f"middle_{match_key}_{over_val}_{under_val}",
            sport=event.get("sport", "football"),
            league=event.get("league", ""),
            home_team=event.get("home_team", ""),
            away_team=event.get("away_team", ""),
            start_time=event.get("start_time", ""),
            is_live=event.get("is_live", False),
            middle_type="totals",
            leg_a={
                "bookmaker": over_bk,
                "event_id": over_id,
                "market": "Total",
                "selection": "Over",
                "odds": odds_a,
                "handicap": over_val,
                "stake": stake_a
            },
            leg_b={
                "bookmaker": under_bk,
                "event_id": under_id,
                "market": "Total",
                "selection": "Under",
                "odds": odds_b,
                "handicap": under_val,
                "stake": stake_b
            },
            gap_start=over_val,
            gap_end=under_val,
            gap_size=gap,
            stake_a=stake_a,
            stake_b=stake_b,
            total_stake=total_stake,
            scenario_double_win=double_win,
            scenario_single_win=max(single_win_a, single_win_b),
            scenario_loss=loss,
            prob_double_win=prob_double,
            prob_single_win=prob_single,
            prob_loss=0.0,
            confidence=cls._calc_confidence(prob_double, guaranteed_profit if arbitrage_sum < 1 else -guaranteed_loss)
        )
        
        return middle
    
    @classmethod
    def _calc_prob_gap(
        cls,
        gap_start: float,
        gap_end: float,
        sport: str = "football"
    ) -> float:
        """
        Расчет вероятности попадания в коридор
        
        Для футбола (среднее голов: 2.5-2.7):
        - ТБ 2.5 + ТМ 3.5 → попадание при 3 голах ≈ 25-30%
        - ТБ 1.5 + ТМ 2.5 → попадание при 2 голах ≈ 30-35%
        
        Для баскетбола (среднее очков: 160-180):
        - Коридоры шире, вероятность ниже
        """
        if sport == "football":
            # Распределение Пуассона для футбола
            avg_goals = 2.6
            
            # Количество целых голов в коридоре
            goals_in_gap = []
            for g in range(int(gap_start) + 1, int(gap_end) + 1):
                goals_in_gap.append(g)
            
            if not goals_in_gap:
                return 0.0
            
            # Вероятность каждого количества голов (упрощенно)
            prob = 0.0
            for goals in goals_in_gap:
                # Формула Пуассона: P(k) = (λ^k * e^-λ) / k!
                import math
                poisson_prob = (avg_goals ** goals * math.exp(-avg_goals)) / math.factorial(goals)
                prob += poisson_prob
            
            return min(prob, 0.5)  # Максимум 50%
        
        elif sport == "basketball":
            # Для баскетбола вероятность ниже из-за большего разброса
            return 0.15
        
        return 0.25  # По умолчанию 25%
    
    @classmethod
    def _calc_confidence(
        cls,
        prob_double: float,
        guaranteed_profit: float
    ) -> float:
        """Расчет уверенности в коридоре"""
        confidence = 0.5
        
        # Бонус за вероятность двойного выигрыша
        confidence += prob_double * 0.3
        
        # Бонус за гарантированный профит
        if guaranteed_profit > 0:
            confidence += min(guaranteed_profit / 10, 0.2)
        else:
            confidence -= abs(guaranteed_profit) / 20
        
        return max(0.0, min(1.0, confidence))
    
    @classmethod
    def _group_by_match(cls, events: List[Dict]) -> Dict[str, List[Dict]]:
        """Группировка событий по матчу"""
        matches = {}
        
        for event in events:
            key = f"{event.get('home_team')}|{event.get('away_team')}|{event.get('start_time')}"
            if key not in matches:
                matches[key] = []
            matches[key].append(event)
        
        return matches
    
    @classmethod
    def filter_profitable_middles(
        cls,
        middles: List[Middle],
        min_confidence: float = 0.6
    ) -> List[Middle]:
        """Фильтрация прибыльных коридоров"""
        return [
            m for m in middles
            if m.confidence >= min_confidence
            and m.scenario_double_win > 0
        ]
    
    @classmethod
    def calculate_optimal_stakes(
        cls,
        middle: Middle,
        total_bank: float = 1000
    ) -> tuple[float, float]:
        """
        Расчет оптимальных ставок для коридора
        
        Возвращает (stake_a, stake_b)
        """
        odds_a = middle.leg_a["odds"]
        odds_b = middle.leg_b["odds"]
        
        # Для коридоров часто используют равные ставки
        # или пропорционально вероятности попадания
        
        stake_a = total_bank / 2
        stake_b = total_bank / 2
        
        return stake_a, stake_b
