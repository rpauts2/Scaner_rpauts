"""
Live Odds Parser
Парсинг LIVE событий в реальном времени
"""
import asyncio
from typing import Dict, List, Any
from datetime import datetime
from loguru import logger
import httpx


class LiveOddsParser:
    """Парсер LIVE odds"""

    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=10.0)
        
        # API endpoints
        self.the_odds_api = "https://api.the-odds-api.com/v4/sports"
        self.betsapi = "https://api.betsapi.com/v1"
        
    async def fetch_live_events(self, sport: str = "soccer") -> List[Dict[str, Any]]:
        """Получение LIVE событий"""
        try:
            # The Odds API
            if self.api_key:
                events = await self._fetch_the_odds_api(sport)
            else:
                # BetsAPI (бесплатно)
                events = await self._fetch_betsapi(sport)
            
            logger.info(f"📥 Получено {len(events)} LIVE событий")
            return events
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения LIVE событий: {e}")
            return []
    
    async def _fetch_the_odds_api(self, sport: str) -> List[Dict[str, Any]]:
        """Получение данных от The Odds API"""
        url = f"{self.the_odds_api}/{sport}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": "eu",
            "markets": "h2h,totals,spreads",
            "oddsFormat": "decimal"
        }
        
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        events = []
        for item in data:
            event = {
                "id": item.get("id"),
                "sport": sport,
                "league": item.get("league_title", ""),
                "home_team": item.get("home_team", ""),
                "away_team": item.get("away_team", ""),
                "start_time": item.get("commence_time", ""),
                "is_live": True,
                "bookmakers": item.get("bookmakers", []),
                "odds": self._parse_the_odds_api_bookmakers(item.get("bookmakers", []))
            }
            events.append(event)
        
        return events
    
    def _parse_the_odds_api_bookmakers(self, bookmakers: List[Dict]) -> List[Dict[str, Any]]:
        """Парсинг коэффициентов от букмекеров"""
        odds = []
        
        for bk in bookmakers:
            bk_name = bk.get("key", "unknown")
            
            for market in bk.get("markets", []):
                market_name = market.get("key", "h2h")
                
                for outcome in market.get("outcomes", []):
                    odds.append({
                        "bookmaker": bk_name,
                        "market": market_name,
                        "selection": outcome.get("name", ""),
                        "value": outcome.get("price", 0),
                        "point": outcome.get("point")
                    })
        
        return odds
    
    async def _fetch_betsapi(self, sport: str) -> List[Dict[str, Any]]:
        """Получение данных от BetsAPI"""
        sport_id = {"soccer": 1, "tennis": 2, "basketball": 18, "hockey": 4}.get(sport, 1)
        
        url = f"{self.betsapi}/inplay_events"
        params = {"sport_id": sport_id}
        
        response = await self.client.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        events = []
        for item in data.get("results", []):
            event = {
                "id": item.get("id"),
                "sport": sport,
                "league": item.get("league", {}).get("name", ""),
                "home_team": item.get("home", {}).get("name", ""),
                "away_team": item.get("away", {}).get("name", ""),
                "start_time": item.get("time", ""),
                "is_live": True,
                "score": item.get("scores", {}),
                "odds": self._parse_betsapi_odds(item.get("odds", {}))
            }
            events.append(event)
        
        return events
    
    def _parse_betsapi_odds(self, odds_data: Dict) -> List[Dict[str, Any]]:
        """Парсинг коэффициентов BetsAPI"""
        odds = []
        
        # 1X2
        if "1" in odds_data:
            for key, value in odds_data["1"].items():
                odds.append({
                    "bookmaker": "betsapi",
                    "market": "1x2",
                    "selection": key,
                    "value": float(value.get("odds", 0))
                })
        
        # Totals
        if "ou" in odds_data:
            for item in odds_data["ou"]:
                odds.append({
                    "bookmaker": "betsapi",
                    "market": "totals",
                    "selection": "over",
                    "value": float(item.get("over", 0)),
                    "point": float(item.get("handicap", 0))
                })
                odds.append({
                    "bookmaker": "betsapi",
                    "market": "totals",
                    "selection": "under",
                    "value": float(item.get("under", 0)),
                    "point": float(item.get("handicap", 0))
                })
        
        return odds
    
    async def find_live_forks(self, events: List[Dict[str, Any]], min_profit: float = 1.0) -> List[Dict[str, Any]]:
        """Поиск LIVE вилок"""
        forks = []
        
        for event in events:
            # Группировка odds по рынкам
            markets = {}
            for odd in event.get("odds", []):
                market_key = f"{odd['market']}_{odd.get('point', '')}"
                if market_key not in markets:
                    markets[market_key] = []
                markets[market_key].append(odd)
            
            # Поиск вилок по каждому рынку
            for market_name, odds_list in markets.items():
                fork = self._find_fork_in_market(odds_list, min_profit)
                if fork:
                    fork["event"] = event
                    fork["market"] = market_name
                    forks.append(fork)
        
        logger.info(f"🎯 Найдено {len(forks)} LIVE вилок")
        return forks
    
    def _find_fork_in_market(self, odds_list: List[Dict], min_profit: float) -> Optional[Dict]:
        """Поиск вилки в одном рынке"""
        if len(odds_list) < 2:
            return None
        
        # Поиск максимальных коэффициентов
        max_odds = {}
        for odd in odds_list:
            selection = odd["selection"]
            value = odd["value"]
            
            if selection not in max_odds or value > max_odds[selection]:
                max_odds[selection] = value
        
        # Расчет арбитража
        if len(max_odds) < 2:
            return None
        
        arb_sum = sum(1 / odd for odd in max_odds.values())
        
        if arb_sum < 1.0:
            profit = (1 / arb_sum - 1) * 100
            
            if profit >= min_profit:
                return {
                    "profit": profit,
                    "arb_sum": arb_sum,
                    "legs": [
                        {"selection": sel, "odds": odd}
                        for sel, odd in max_odds.items()
                    ]
                }
        
        return None
    
    async def close(self):
        """Закрытие клиента"""
        await self.client.aclose()


# Глобальный парсер
live_parser = LiveOddsParser()
