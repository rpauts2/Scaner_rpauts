"""
Парсер Pinnacle (эталонный букмекер)
Использует официальный API Pinnacle
"""
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from loguru import logger

from .base import BaseParser, Event, Odds


class PinnacleParser(BaseParser):
    """
    Парсер Pinnacle
    Использует API v2 (требуется авторизация)
    """

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(
            name="pinnacle",
            base_url="https://api.pinnacle.com/v2",
            headers={
                "Accept": "application/json",
            }
        )
        self.api_key = api_key
        self.auth_endpoint = "https://www.pinnacle.com/apiv1"
        self._access_token: Optional[str] = None
        self._token_expires: Optional[datetime] = None

    async def _authenticate(self) -> bool:
        """Получение токена доступа"""
        if not self.api_key:
            logger.warning("Pinnacle: API ключ не предоставлен, используем публичный endpoint")
            return False

        try:
            # Базовая авторизация
            import base64
            credentials = base64.b64encode(self.api_key.encode()).decode()
            self.headers["Authorization"] = f"Basic {credentials}"
            return True
        except Exception as e:
            logger.error(f"Pinnacle: ошибка авторизации: {e}")
            return False

    async def fetch_events(self) -> List[Event]:
        """Получить все события"""
        if self.api_key and not self._access_token:
            await self._authenticate()

        live_events = await self.parse_live()
        prematch_events = await self.parse_prematch()
        return live_events + prematch_events

    async def parse_live(self) -> List[Event]:
        """Парсинг Live событий"""
        logger.info("Pinnacle: парсинг Live событий")
        events = []

        if not self.api_key:
            # Эмуляция для демонстрации без API ключа
            return await self._fetch_mock_live()

        try:
            # Запрос к API live событий
            response = await self._request(
                f"{self.base_url}/sports/29/leagues",
                headers=self.headers
            )

            if response:
                events = await self._parse_leagues(response, is_live=True)

        except Exception as e:
            logger.error(f"Pinnacle Live парсинг ошибка: {e}")

        return events

    async def parse_prematch(self) -> List[Event]:
        """Парсинг прематч событий"""
        logger.info("Pinnacle: парсинг Prematch событий")
        events = []

        if not self.api_key:
            return await self._fetch_mock_prematch()

        try:
            # Запрос к API прематч событий
            response = await self._request(
                f"{self.base_url}/sports/29/leagues/prematch",
                headers=self.headers
            )

            if response:
                events = await self._parse_leagues(response, is_live=False)

        except Exception as e:
            logger.error(f"Pinnacle Prematch парсинг ошибка: {e}")

        return events

    async def _parse_leagues(self, data: Dict[str, Any], is_live: bool) -> List[Event]:
        """Разбор данных лиг и событий"""
        events = []

        for league in data.get("leagues", []):
            league_id = league.get("id")
            league_name = league.get("name", "")

            # Получаем события лиги
            events_data = await self._fetch_league_events(league_id, is_live)
            for event_data in events_data:
                event = self._parse_event(event_data, league_name, is_live)
                if event:
                    events.append(event)

        return events

    async def _fetch_league_events(self, league_id: int, is_live: bool) -> List[Dict[str, Any]]:
        """Получение событий конкретной лиги"""
        try:
            endpoint = "live" if is_live else ""
            response = await self._request(
                f"{self.base_url}/sports/29/leagues/{league_id}/events/{endpoint}",
                headers=self.headers
            )
            return response.get("events", []) if response else []
        except Exception as e:
            logger.error(f"Pinnacle: ошибка получения событий лиги: {e}")
            return []

    def _parse_event(self, event_data: Dict[str, Any], league: str, is_live: bool) -> Optional[Event]:
        """Разбор одного события"""
        try:
            event_id = str(event_data.get("id", ""))
            sport = "football"

            # Команды
            home_team = ""
            away_team = ""
            participants = event_data.get("periods", [{}])[0].get("participant", [])
            if len(participants) >= 2:
                home_team = self._normalize_team_name(participants[0].get("name", ""))
                away_team = self._normalize_team_name(participants[1].get("name", ""))

            # Время начала
            starts = event_data.get("starts", "")
            start_time = datetime.utcnow()
            if starts:
                try:
                    start_time = datetime.fromisoformat(starts.replace("Z", "+00:00"))
                except:
                    pass

            # Коэффициенты
            odds = self._parse_odds(event_data.get("periods", []))

            return Event(
                id=f"pinnacle_{event_id}",
                sport=sport,
                league=league,
                home_team=home_team,
                away_team=away_team,
                start_time=start_time,
                odds=odds,
                is_live=is_live,
                bookmaker="pinnacle"
            )

        except Exception as e:
            logger.warning(f"Pinnacle: ошибка разбора события: {e}")
            return None

    def _parse_odds(self, periods: List[Dict[str, Any]]) -> List[Odds]:
        """Парсинг коэффициентов из периодов"""
        odds = []

        for period in periods:
            period_number = period.get("number", 0)
            if period_number != 0:  # Только полное событие
                continue

            # 1X2 (Moneyline)
            if "moneyline" in period:
                ml = period["moneyline"]
                if "home" in ml:
                    value = self._parse_odds_value(ml["home"])
                    if value:
                        odds.append(Odds(market="1X2", selection="1", value=value))
                if "draw" in ml:
                    value = self._parse_odds_value(ml["draw"])
                    if value:
                        odds.append(Odds(market="1X2", selection="X", value=value))
                if "away" in ml:
                    value = self._parse_odds_value(ml["away"])
                    if value:
                        odds.append(Odds(market="1X2", selection="2", value=value))

            # Тоталы
            if "totals" in period:
                for total in period["totals"]:
                    value = total.get("points", 0)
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

            # Форы (Spreads)
            if "spreads" in period:
                for spread in period["spreads"]:
                    value = spread.get("points", 0)
                    if "home" in spread:
                        odds_value = self._parse_odds_value(spread["home"])
                        if odds_value:
                            odds.append(Odds(
                                market="Handicap",
                                selection="1",
                                value=odds_value,
                                handicap=float(value)
                            ))
                    if "away" in spread:
                        odds_value = self._parse_odds_value(spread["away"])
                        if odds_value:
                            odds.append(Odds(
                                market="Handicap",
                                selection="2",
                                value=odds_value,
                                handicap=float(value)
                            ))

        return odds

    async def _fetch_mock_live(self) -> List[Event]:
        """
        Эмуляция данных для демонстрации (без API ключа)
        В продакшене нужен реальный API ключ Pinnacle
        """
        await asyncio.sleep(0.1)  # Имитация запроса
        return []

    async def _fetch_mock_prematch(self) -> List[Event]:
        """Эмуляция прематч данных"""
        await asyncio.sleep(0.1)
        return []
