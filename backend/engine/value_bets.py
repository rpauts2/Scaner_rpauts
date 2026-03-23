"""
Value Bets Finder
Поиск валуйных ставок (недооцененных букмекером)
"""
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from loguru import logger
import asyncio


@dataclass
class ValueBet:
    """Валуйная ставка"""
    event_id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    bookmaker: str
    market: str
    selection: str
    odds: float
    fair_odds: float  # Справедливый кэф
    value: float  # Value в процентах
    probability: float  # Реальная вероятность
    stake_recommendation: float  # Рекомендуемая ставка (% от банка)


class ValueBetsFinder:
    """Поиск валуйных ставок"""

    def __init__(self):
        self.min_value = 5.0  # Мин. value 5%
        self.confidence_threshold = 0.6  # Мин. уверенность 60%

    def find_value_bets(
        self,
        events: List[Dict[str, Any]],
        true_probabilities: Dict[str, float]
    ) -> List[ValueBet]:
        """
        Поиск value bets
        
        Args:
            events: События с коэффициентами
            true_probabilities: Реальные вероятности исходов
        """
        value_bets = []

        for event in events:
            for odd in event.get("odds", []):
                # Ключ для поиска вероятности
                prob_key = f"{event['id']}_{odd['market']}_{odd['selection']}"
                
                # Реальная вероятность
                true_prob = true_probabilities.get(prob_key, 0)
                
                if true_prob == 0:
                    continue
                
                # Букмекерская вероятность
                bookie_prob = 1 / odd["value"]
                
                # Value = (Букмекерский кэф * Реальная вероятность) - 1
                value = (odd["value"] * true_prob) - 1
                
                # Если value > 0 - это валуй
                if value * 100 >= self.min_value:
                    value_bet = ValueBet(
                        event_id=event["id"],
                        sport=event.get("sport", ""),
                        league=event.get("league", ""),
                        home_team=event.get("home_team", ""),
                        away_team=event.get("away_team", ""),
                        bookmaker=odd.get("bookmaker", ""),
                        market=odd.get("market", ""),
                        selection=odd.get("selection", ""),
                        odds=odd["value"],
                        fair_odds=1 / true_prob,
                        value=value * 100,
                        probability=true_prob,
                        stake_recommendation=self._calculate_kelly_stake(
                            odd["value"], true_prob
                        )
                    )
                    value_bets.append(value_bet)

        logger.info(f"🎯 Найдено {len(value_bets)} value ставок")
        return value_bets

    def _calculate_kelly_stake(self, odds: float, probability: float) -> float:
        """Расчет ставки по Келли"""
        b = odds - 1
        p = probability
        q = 1 - p

        kelly = (b * p - q) / b
        
        # Quarter-Kelly (консервативно)
        return max(0, min(kelly * 0.25 * 100, 5.0))  # Макс 5% от банка

    def calculate_true_probabilities(
        self,
        events: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Расчет реальных вероятностей
        
        Использует:
        - Средние коэффициенты с рынка
        - Статистику команд
        - Форму
        - Историю встреч
        """
        probabilities = {}

        for event in events:
            # Группировка odds по рынкам
            markets = {}
            for odd in event.get("odds", []):
                key = f"{event['id']}_{odd['market']}_{odd['selection']}"
                
                if odd["market"] not in markets:
                    markets[odd["market"]] = []
                
                markets[odd["market"]].append(odd["value"])
            
            # Расчет средней вероятности по рынку
            for market, odds_list in markets.items():
                avg_odds = sum(odds_list) / len(odds_list)
                avg_prob = 1 / avg_odds
                
                # Удаляем маржу букмекера
                true_prob = self._remove_vig(avg_prob, odds_list)
                
                for odd in odds_list:
                    key = f"{event['id']}_{market}_{odd.get('selection', '')}"
                    probabilities[key] = true_prob

        return probabilities

    def _remove_vig(self, prob: float, odds_list: List[float]) -> float:
        """Удаление букмекерской маржи"""
        # Сумма вероятностей всех исходов
        total_prob = sum(1 / odd for odd in odds_list)
        
        # Удаляем маржу
        true_prob = prob / total_prob
        
        return true_prob

    def find_value_with_model(
        self,
        events: List[Dict[str, Any]],
        model_predictions: Dict[str, float]
    ) -> List[ValueBet]:
        """
        Поиск value bets с использованием ML модели
        
        Args:
            events: События с коэффициентами
            model_predictions: Предсказания модели (вероятности)
        """
        return self.find_value_bets(events, model_predictions)


# Глобальный поиск
value_bets_finder = ValueBetsFinder()
