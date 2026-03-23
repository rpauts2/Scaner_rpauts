"""
Парсер Marathonbet
Получает данные из внутреннего JSON API
"""
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

from .base import BaseParser, Event, Odds


class MarathonParser(BaseParser):
    """Парсер Marathonbet"""

    def __init__(self):
        super().__init__(
            name="marathon",
            base_url="https://www.marathonbet.ru",
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json",
                "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
                "Referer": "https://www.marathonbet.ru/ru/live/"
            }
        )
        # Внутренние API endpoints (нужно актуализировать через DevTools)
        self.api_live = "https://www.marathonbet.ru/ru/live/view.htm"
        self.api_prematch = "https://www.marathonbet.ru/ru/prematch/view.htm"
        self.json_endpoint = "https://www.marathonbet.ru/ru/betting/live"

    async def fetch_events(self) -> List[Event]:
        """Получить все события (Live + Prematch)"""
        live_events = await self.parse_live()
        prematch_events = await self.parse_prematch()
        return live_events + prematch_events

    async def parse_live(self) -> List[Event]:
        """Парсинг Live событий"""
        logger.info("Marathon: парсинг Live событий")
        events = []

        try:
            # Запрос к внутреннему API
            data = await self._request(
                self.json_endpoint,
                params={"pageAction": "getEntries", "sportId": "1"}  # Футбол
            )

            if data:
                events = self._parse_events_data(data, is_live=True)

        except Exception as e:
            logger.error(f"Marathon Live парсинг ошибка: {e}")

        return events

    async def parse_prematch(self) -> List[Event]:
        """Парсинг прематч событий"""
        logger.info("Marathon: парсинг Prematch событий")
        events = []

        # Аналогично Live, но другой endpoint
        # Требуется актуализировать URL через DevTools

        return events

    def _parse_events_data(self, data: Dict[str, Any], is_live: bool) -> List[Event]:
        """Разбор данных событий из JSON"""
        events = []

        # Структура JSON зависит от реального API
        # Это примерная структура, нужно адаптировать под реальный ответ
        for event_data in data.get("events", []):
            try:
                event = self._parse_event(event_data, is_live)
                if event:
                    events.append(event)
            except Exception as e:
                logger.warning(f"Marathon: ошибка парсинга события: {e}")

        return events

    def _parse_event(self, event_data: Dict[str, Any], is_live: bool) -> Optional[Event]:
        """Разбор одного события"""
        try:
            event_id = str(event_data.get("id", ""))
            sport = "football"  # По умолчанию, можно брать из данных
            league = event_data.get("league", {}).get("name", "")
            home_team = self._normalize_team_name(event_data.get("home", ""))
            away_team = self._normalize_team_name(event_data.get("away", ""))

            # Парсинг времени
            start_time = datetime.utcnow()
            if "startTime" in event_data:
                start_time = datetime.fromisoformat(event_data["startTime"].replace("Z", "+00:00"))

            # Парсинг коэффициентов
            odds = self._parse_odds(event_data.get("odds", {}))

            return Event(
                id=f"marathon_{event_id}",
                sport=sport,
                league=league,
                home_team=home_team,
                away_team=away_team,
                start_time=start_time,
                odds=odds,
                is_live=is_live,
                bookmaker="marathon"
            )

        except Exception as e:
            logger.warning(f"Marathon: ошибка разбора события: {e}")
            return None

    def _parse_odds(self, odds_data: Dict[str, Any]) -> List[Odds]:
        """Парсинг коэффициентов события"""
        odds = []

        # 1X2 рынок
        if "1x2" in odds_data:
            market = odds_data["1x2"]
            if "1" in market:
                value = self._parse_odds_value(market["1"])
                if value:
                    odds.append(Odds(market="1X2", selection="1", value=value))
            if "X" in market:
                value = self._parse_odds_value(market["X"])
                if value:
                    odds.append(Odds(market="1X2", selection="X", value=value))
            if "2" in market:
                value = self._parse_odds_value(market["2"])
                if value:
                    odds.append(Odds(market="1X2", selection="2", value=value))

        # Тоталы
        if "totals" in odds_data:
            for total in odds_data["totals"]:
                value = total.get("value", 0)
                if "over" in total:
                    odds_value = self._parse_odds_value(total["over"])
                    if odds_value:
                        odds.append(Odds(
                            market="Total",
                            selection="Over",
                            value=odds_value,
                            handicap=float(value)
                        ))
                if "under" in total:
                    odds_value = self._parse_odds_value(total["under"])
                    if odds_value:
                        odds.append(Odds(
                            market="Total",
                            selection="Under",
                            value=odds_value,
                            handicap=float(value)
                        ))

        # Форы
        if "handicaps" in odds_data:
            for handicap in odds_data["handicaps"]:
                value = handicap.get("value", 0)
                if "home" in handicap:
                    odds_value = self._parse_odds_value(handicap["home"])
                    if odds_value:
                        odds.append(Odds(
                            market="Handicap",
                            selection="1",
                            value=odds_value,
                            handicap=float(value)
                        ))
                if "away" in handicap:
                    odds_value = self._parse_odds_value(handicap["away"])
                    if odds_value:
                        odds.append(Odds(
                            market="Handicap",
                            selection="2",
                            value=odds_value,
                            handicap=float(value)
                        ))

        return odds
