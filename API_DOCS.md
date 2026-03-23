# API Документация

## Backend Modules

### Parsers (Парсеры)

#### BaseParser
Базовый класс для всех парсеров.

```python
from backend.parsers.base import BaseParser, Event, Odds

class MyParser(BaseParser):
    async def fetch_events(self) -> List[Event]:
        # Получить все события
        pass

    async def parse_live(self) -> List[Event]:
        # Парсинг Live событий
        pass

    async def parse_prematch(self) -> List[Event]:
        # Парсинг прематч событий
        pass
```

#### Event
```python
@dataclass
class Event:
    id: str              # Уникальный ID у букмекера
    sport: str           # Вид спорта
    league: str          # Лига
    home_team: str       # Домашняя команда
    away_team: str       # Гостевая команда
    start_time: datetime # Время начала
    odds: List[Odds]     # Коэффициенты
    is_live: bool        # Live или прематч
    bookmaker: str       # Название БК
```

#### Odds
```python
@dataclass
class Odds:
    market: str          # Тип рынка (1X2, Total, Handicap)
    selection: str       # Выбор (1, X, 2, Over, Under)
    value: float         # Значение коэффициента
    handicap: float      # Фора/тотал
    timestamp: datetime  # Время получения
```

---

### Mapping (Склейка событий)

#### TeamNormalizer
```python
from backend.mapping import TeamNormalizer

# Нормализация названия
normalized = TeamNormalizer.normalize("Manchester United")
# Результат: "man utd"

# Получение канонического имени
canonical = TeamNormalizer.get_canonical_name("Man U")
# Результат: "man utd"

# Извлечение ключевых слов
keywords = TeamNormalizer.extract_keywords("Liverpool FC")
# Результат: ["liverpool"]
```

#### EventMatcher
```python
from backend.mapping import EventMatcher

# Сравнение двух команд
score = EventMatcher.compare_teams("Man Utd", "Manchester United")
# Результат: 1.0 (полное совпадение)

# Сравнение событий
match = EventMatcher.compare_events(
    "Man Utd", "Liverpool",      # Команды 1
    "Manchester United", "Liverpool"  # Команды 2
)
print(match.is_match)       # True
print(match.total_score)    # 0.95

# Поиск совпадения среди кандидатов
candidates = [
    ("Team A", "Team B", {"id": 1}),
    ("Team C", "Team D", {"id": 2})
]
match = EventMatcher.find_match("Team A", "Team B", candidates)
```

---

### Engine (Математический движок)

#### ForkCalculator
```python
from backend.engine import ForkCalculator

# Расчет арбитража
odds = [2.1, 2.1]
profit = ForkCalculator.calculate_arbitrage(odds)
# Результат: ~0.48%

# Расчет ставок
stakes = ForkCalculator.calculate_stakes(odds, total_stake=1000)
# Результат: [500.0, 500.0]

# Поиск вилок 1X2
forks = ForkCalculator.find_forks_1x2(events_dict)

# Поиск вилок на тоталах
forks = ForkCalculator.find_forks_totals(events_dict, tolerance=0.5)
```

#### Fork
```python
@dataclass
class Fork:
    id: str
    sport: str
    league: str
    home_team: str
    away_team: str
    start_time: str
    is_live: bool
    legs: List[ForkLeg]
    total_profit: float      # Доходность %
    total_stake: float       # Общий банк
    roi: float
    market_type: str
    confidence: float        # Уверенность 0.0-1.0
    warning: str
```

#### ErrorDetector
```python
from backend.engine import ErrorDetector

# Проверка на очевидные ошибки
reports = ErrorDetector.check_obvious_error(odds)

# Проверка движения коэффициентов
reports = ErrorDetector.check_odds_movement(
    bookmaker="marathon",
    event_id="12345",
    current_odds=odds
)

# Проверка вилки на валидность
is_valid, reports = ErrorDetector.check_fork_validity(fork)

# Фильтрация безопасных вилок
safe_forks = ErrorDetector.filter_safe_forks(all_forks)
```

#### RulesChecker
```python
from backend.engine import RulesChecker, SportType

# Проверка совместимости правил
is_compatible, differences = RulesChecker.check_rules_compatibility(
    "pinnacle", "marathon",
    SportType.FOOTBALL,
    "1X2"
)

# Получение уровня предупреждения
level = RulesChecker.get_warning_level(
    "pinnacle", "marathon",
    SportType.TENNIS,
    "Total"
)
# Результат: "safe", "caution", или "danger"

# Проверка безопасности пары
is_safe = RulesChecker.is_safe_pair("pinnacle", "marathon")
```

---

### Storage (Redis)

#### RedisClient
```python
from backend.storage import RedisClient

# Подключение
redis = RedisClient(host="localhost", port=6379)

# Сохранение события
redis.save_event(event, ttl=300)

# Получение события
event_data = redis.get_event("marathon", "12345")

# Получение коэффициентов
odds = redis.get_odds("marathon", "12345")

# Обновление коэффициентов
redis.update_odds("marathon", "12345", new_odds)

# Получение всех событий
events = redis.get_all_events(sport="football", is_live=True)

# Статистика
stats = redis.get_stats()
```

---

## Примеры использования

### Быстрый старт
```python
import asyncio
from backend.parsers.marathon import MarathonParser
from backend.mapping import EventMatcher

async def main():
    async with MarathonParser() as parser:
        events = await parser.fetch_live()

        # Нормализация
        for event in events:
            home = TeamNormalizer.normalize(event.home_team)
            away = TeamNormalizer.normalize(event.away_team)
            print(f"{home} vs {away}")

asyncio.run(main())
```

### Поиск вилок
```python
from backend.engine import ForkCalculator, ErrorDetector

# events_dict = {id: Event, ...}
forks = ForkCalculator.find_forks_1x2(events_dict)
safe_forks = ErrorDetector.filter_safe_forks(forks)

for fork in safe_forks:
    print(f"{fork.home_team} vs {fork.away_team}: {fork.total_profit:.2f}%")
```

### Полный цикл
```python
from backend.main import VilkiScanner
from backend.config import load_config

async def main():
    config = load_config()
    scanner = VilkiScanner(config)
    await scanner.initialize()
    await scanner.run_cycle()

asyncio.run(main())
```

---

## Конфигурация

### config.ini
```ini
[redis]
host = localhost
port = 6379
db = 0
password =

[server]
reference_bookmaker = pinnacle
update_interval = 1.0
min_profitability = 1.0
max_odds_threshold = 5.0

[parsers]
enabled = ["pinnacle", "marathon", "fonbet", "olimp"]

[desktop]
auto_bet = false
anti_detect = true
mouse_simulation = true
```

---

## Логирование

```python
from loguru import logger

logger.info("Информация")
logger.warning("Предупреждение")
logger.error("Ошибка")
logger.debug("Отладка")
```

Логи сохраняются в `logs/scanner_YYYY-MM-DD.log`
