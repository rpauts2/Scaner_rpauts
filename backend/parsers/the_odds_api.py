"""
The Odds API Parser
Парсер The Odds API для LIVE вилок
"""
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from loguru import logger
import aiohttp


class TheOddsParser:
    """Парсер The Odds API"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.the-odds-api.com/v4"
        self.session = None
        
        # Виды спорта
        self.sports = {
            "soccer": "football",
            "tennis": "tennis",
            "basketball": "basketball",
            "ice_hockey": "hockey",
            "americanfootball": "american_football",
            "baseball": "baseball"
        }

    async def initialize(self):
        """Инициализация сессии"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"User-Agent": "Mozilla/5.0"}
        )
        logger.info("✅ The Odds API сессия инициализирована")

    async def close(self):
        """Закрытие сессии"""
        if self.session:
            await self.session.close()
            logger.info("✅ The Odds API сессия закрыта")

    async def get_live_odds(self, sport: str = "soccer") -> List[Dict[str, Any]]:
        """
        Получение LIVE коэффициентов
        
        Args:
            sport: Вид спорта (soccer, tennis, basketball, etc.)
        
        Returns:
            Список событий с коэффициентами
        """
        if not self.session:
            await self.initialize()
        
        url = f"{self.base_url}/sports/{sport}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": "eu",
            "markets": "h2h,totals,spreads",
            "oddsFormat": "decimal"
        }
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"📥 Получено {len(data)} LIVE событий ({sport})")
                    return self._parse_live_events(data)
                else:
                    logger.error(f"❌ Ошибка API: {response.status}")
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Ошибка получения LIVE odds: {e}")
            return []

    def _parse_live_events(self, data: List[Dict]) -> List[Dict[str, Any]]:
        """Парсинг LIVE событий"""
        events = []
        
        for item in data:
            try:
                event = {
                    "id": item.get("id"),
                    "sport": item.get("sport_key"),
                    "league": item.get("sport_title"),
                    "home_team": item.get("home_team"),
                    "away_team": item.get("away_team"),
                    "start_time": item.get("commence_time"),
                    "is_live": self._is_live(item.get("commence_time")),
                    "bookmakers": self._parse_bookmakers(item.get("bookmakers", []))
                }
                events.append(event)
                
            except Exception as e:
                logger.debug(f"Ошибка парсинга события: {e}")
                continue
        
        return events

    def _is_live(self, commence_time: str) -> bool:
        """Проверка что событие LIVE"""
        try:
            start_time = datetime.fromisoformat(commence_time.replace("Z", "+00:00"))
            now = datetime.utcnow()
            
            # Событие началось и еще не закончилось
            return now > start_time
            
        except:
            return False

    def _parse_bookmakers(self, bookmakers: List[Dict]) -> List[Dict[str, Any]]:
        """Парсинг букмекеров с коэффициентами"""
        result = []
        
        for bk in bookmakers:
            bk_name = bk.get("key", "unknown")
            
            for market in bk.get("markets", []):
                market_name = market.get("key", "h2h")
                
                for outcome in market.get("outcomes", []):
                    result.append({
                        "bookmaker": bk_name,
                        "market": market_name,
                        "selection": outcome.get("name"),
                        "value": outcome.get("price", 0),
                        "point": outcome.get("point")
                    })
        
        return result

    async def get_sports(self) -> List[str]:
        """Получение списка доступных видов спорта"""
        if not self.session:
            await self.initialize()
        
        url = f"{self.base_url}/sports"
        params = {"apiKey": self.api_key}
        
        try:
            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    return [sport["key"] for sport in data]
                return []
        except:
            return []

    async def get_live_forks(
        self,
        sport: str = "soccer",
        min_profit: float = 1.0
    ) -> List[Dict[str, Any]]:
        """
        Поиск LIVE вилок
        
        Args:
            sport: Вид спорта
            min_profit: Минимальный процент прибыли
        
        Returns:
            Список LIVE вилок
        """
        # Получение LIVE событий
        events = await self.get_live_odds(sport)
        
        forks = []
        
        # Поиск вилок по каждому событию
        for event in events:
            fork = self._find_fork_in_event(event, min_profit)
            
            if fork:
                forks.append(fork)
        
        logger.info(f"🎯 Найдено {len(forks)} LIVE вилок ({sport})")
        return forks

    def _find_fork_in_event(
        self,
        event: Dict[str, Any],
        min_profit: float
    ) -> Optional[Dict[str, Any]]:
        """Поиск вилки в одном событии"""
        
        # Группировка коэффициентов по рынкам
        markets = {}
        
        for bk_data in event.get("bookmakers", []):
            market_key = f"{bk_data['market']}_{bk_data.get('point', '')}"
            
            if market_key not in markets:
                markets[market_key] = []
            
            markets[market_key].append(bk_data)
        
        # Поиск вилок по каждому рынку
        for market_name, odds_list in markets.items():
            fork = self._calculate_fork(odds_list, min_profit)
            
            if fork:
                fork["event"] = event
                fork["market"] = market_name
                return fork
        
        return None

    def _calculate_fork(
        self,
        odds_list: List[Dict],
        min_profit: float
    ) -> Optional[Dict[str, Any]]:
        """Расчет вилки"""
        
        if len(odds_list) < 2:
            return None
        
        # Поиск максимальных коэффициентов для каждого исхода
        max_odds = {}
        
        for odd in odds_list:
            selection = odd.get("selection")
            value = odd.get("value", 0)
            
            if selection not in max_odds or value > max_odds[selection]:
                max_odds[selection] = value
        
        # Нужно минимум 2 исхода
        if len(max_odds) < 2:
            return None
        
        # Расчет арбитража
        arb_sum = sum(1 / odd for odd in max_odds.values())
        
        if arb_sum < 1.0:
            profit = (1 / arb_sum - 1) * 100
            
            if profit >= min_profit:
                return {
                    "profit": profit,
                    "arb_sum": arb_sum,
                    "legs": [
                        {
                            "selection": sel,
                            "odds": odd,
                            "stake_percent": (1 / odd) / arb_sum * 100
                        }
                        for sel, odd in max_odds.items()
                    ]
                }
        
        return None


# Глобальный парсер
the_odds_parser = None


def get_odds_parser(api_key: str) -> TheOddsParser:
    """Получение парсера The Odds API"""
    global the_odds_parser
    
    if the_odds_parser is None:
        the_odds_parser = TheOddsParser(api_key)
    
    return the_odds_parser
