"""
Базовый класс парсера
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
import httpx
from loguru import logger


@dataclass
class Odds:
    """Коэффициенты для события"""
    market: str  # Тип рынка (1X2, Total, Handicap)
    selection: str  # Выбор (1, X, 2, Over, Under)
    value: float  # Значение коэффициента
    handicap: Optional[float] = None  # Фора/тотал
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Event:
    """Спортивное событие"""
    id: str  # Уникальный ID у букмекера
    sport: str  # Вид спорта
    league: str  # Лига
    home_team: str  # Домашняя команда
    away_team: str  # Гостевая команда
    start_time: datetime  # Время начала
    odds: List[Odds] = field(default_factory=list)  # Коэффициенты
    is_live: bool = False  # Live или прематч
    bookmaker: str = ""  # Название БК


class BaseParser(ABC):
    """Базовый класс для всех парсеров"""

    def __init__(self, name: str, base_url: str, headers: Optional[Dict[str, str]] = None):
        self.name = name
        self.base_url = base_url
        self.headers = headers or {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Accept": "application/json"
        }
        self._client: Optional[httpx.AsyncClient] = None
        logger.info(f"Парсер {name} инициализирован")

    async def __aenter__(self):
        self._client = httpx.AsyncClient(
            headers=self.headers,
            timeout=30.0,
            follow_redirects=True
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            await self._client.aclose()

    @abstractmethod
    async def fetch_events(self) -> List[Event]:
        """Получить список событий"""
        pass

    @abstractmethod
    async def parse_live(self) -> List[Event]:
        """Парсинг Live событий"""
        pass

    @abstractmethod
    async def parse_prematch(self) -> List[Event]:
        """Парсинг прематч событий"""
        pass

    async def _request(self, url: str, method: str = "GET", **kwargs) -> Optional[Dict[str, Any]]:
        """HTTP запрос к API букмекера"""
        try:
            response = await self._client.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP ошибка {self.name}: {e}")
        except httpx.RequestError as e:
            logger.error(f"Ошибка запроса {self.name}: {e}")
        except Exception as e:
            logger.error(f"Неизвестная ошибка {self.name}: {e}")
        return None

    def _normalize_team_name(self, name: str) -> str:
        """Нормализация названия команды"""
        # Базовая нормализация, детальная будет в mapping модуле
        return name.strip().title()

    def _parse_odds_value(self, value: Any) -> Optional[float]:
        """Парсинг значения коэффициента"""
        try:
            if isinstance(value, (int, float)):
                return float(value)
            elif isinstance(value, str):
                return float(value.replace(",", "."))
        except (ValueError, TypeError):
            return None
        return None
