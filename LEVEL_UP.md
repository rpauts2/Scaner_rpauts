# 🚀 Level Up Guide — Продвинутые модули

## Обзор улучшений

Этот документ описывает продвинутые модули, которые превращают базовый сканер в **профессиональную систему** для арбитража.

---

## 📋 Содержание

1. [Advanced Anti-Detect](#1-advanced-anti-detect)
2. [Proxy Manager](#2-proxy-manager)
3. [Human-Like Behavior](#3-human-like-behavior)
4. [Global ID Mapping](#4-global-id-mapping)
5. [Telegram Notifications](#5-telegram-notifications)
6. [Multi-Tab Dashboard](#6-multi-tab-dashboard)
7. [Archives & Statistics](#7-archives--statistics)

---

## 1. Advanced Anti-Detect

### Зачем нужно?
Букмекеры (особенно топовые like Marathon, Fonbet) детектируют Playwright по:
- `navigator.webdriver` флагу
- Специфическим JavaScript API
- WebGL fingerprint
- Audio context fingerprint

### Решение: `backend/antidetect/fingerprint.py`

#### FingerprintGenerator
Генерирует уникальный профиль для каждой сессии:

```python
from backend.antidetect import FingerprintGenerator

generator = FingerprintGenerator()
profile = generator.generate(country="RU", city="Moscow")

# Профиль содержит:
# - User-Agent (реалистичный, 2024-2025)
# - Screen resolution (популярные: 1920x1080, 1366x768...)
# - WebGL vendor/renderer (Intel, NVIDIA, AMD)
# - Audio fingerprint (случайный шум)
# - Canvas fingerprint (хэш)
# - Geo coordinates (с рандомизацией)
```

#### StealthEngine
Применяет паттерны скрытия:

```python
from backend.antidetect import StealthEngine

engine = StealthEngine(profile)
await engine.apply_stealth(page)

# Что делает:
# 1. Скрывает navigator.webdriver
# 2. Подменяет User-Agent и platform
# 3. Подменяет languages
# 4. Подменяет screen параметры
# 5. Подменяет hardware (concurrency, memory)
# 6. Подменяет WebGL vendor/renderer
# 7. Искажает Audio Context
# 8. Искажает Canvas fingerprint
# 9. Устанавливает geolocation
# 10. WebRTC leak protection
```

#### AntiDetectManager
Управление профилями:

```python
from backend.antidetect import AntiDetectManager

manager = AntiDetectManager()

# Создание профиля
profile = manager.create_profile("account_1", country="RU", city="Moscow")

# Применение к странице
await manager.apply_profile_to_page("account_1", page)

# Ротация (новый fingerprint)
manager.rotate_profile("account_1", country="DE", city="Berlin")

# Сохранение/загрузка
manager.save_profile_to_file("account_1", "profiles/account_1.json")
manager.load_profile_from_file("account_1", "profiles/account_1.json")
```

### Настройка для Desktop клиента

В `desktop/bot/betting_bot.py`:

```python
bot = BettingBot(
    anti_detect=True,        # Включить антидетект
    mouse_simulation=True,   # Эмуляция мыши
    warm_up_enabled=True,    # Warm-up перед ставкой
    headless=False           # Видимый браузер (для отладки)
)
```

---

## 2. Proxy Manager

### Зачем нужно?
- 1 аккаунт = 1 IP (иначе бан за мультискаунт)
- Geo-соответствие: аккаунт из Москвы → прокси Москвы
- Ротация прокси каждые 30 минут

### Использование: `backend/proxy/manager.py`

```python
from backend.proxy import ProxyManager, ProxyType

manager = ProxyManager(check_interval=300)  # Проверка каждые 5 минут

# Добавление прокси
manager.add_proxy(
    proxy_id="proxy_moscow_1",
    host="123.45.67.89",
    port=8080,
    country="RU",
    city="Moscow",
    username="user",
    password="pass",
    proxy_type=ProxyType.HTTPS,
    rotation_minutes=30
)

# Geo-Match: подбор прокси под аккаунт
proxy = manager.geo_match(country="RU", city="Moscow", min_reliability=0.8)

# Привязка к аккаунту
manager.bind_proxy_to_account("proxy_moscow_1", "account_1")

# Проверка всех прокси
await manager.check_all_proxies()

# Автопроверка
manager.start_auto_check()

# Статистика
stats = manager.get_stats()
# {
#     "total": 10,
#     "active": 8,
#     "dead": 2,
#     "avg_reliability": 0.92,
#     "countries": {"RU": 5, "DE": 3, "TR": 2}
# }
```

### Интеграция с BettingBot

```python
from backend.proxy import proxy_manager
from desktop.bot import BettingBot, AccountConfig

# Настройка прокси
proxy_manager.add_proxy(
    proxy_id="acc1_proxy",
    host="...",
    port=8080,
    country="RU",
    city="Moscow"
)

# Создание бота
bot = BettingBot(anti_detect=True)

# Привязка прокси к аккаунту
proxy_manager.bind_proxy_to_account("acc1_proxy", "account_1")

# При инициализации браузера прокси применится автоматически
```

---

## 3. Human-Like Behavior

### Зачем нужно?
БК видят паттерны ботов:
- Мгновенный клик после загрузки страницы
- Прямая траектория мыши
- Одинаковые задержки между действиями

### Решение: `HumanBehaviorSimulator`

#### Паузы («раздумия»)

```python
from desktop.bot import HumanBehaviorSimulator

# Случайная пауза 1.5-3 секунды
await HumanBehaviorSimulator.human_pause()

# Пауза с множителем (3-6 секунд)
await HumanBehaviorSimulator.human_pause(multiplier=2.0)
```

#### Движение мыши по кривой Безье

```python
# Прямая линия (бот)
await page.mouse.move(500, 300)

# Кривая Безье (человек)
await HumanBehaviorSimulator.human_mouse_move(
    page, 
    target_x=500, 
    target_y=300, 
    duration=1.0  # секунда
)
```

#### Human Click

```python
# Бот-клик (мгновенный)
await page.click("button")

# Human-клик (с движением и паузами)
await HumanBehaviorSimulator.human_click(page, "button")
```

#### Human Type

```python
# Бот-ввод (равномерные задержки)
await page.fill("input", "text")

# Human-ввод (случайные задержки + паузы)
await HumanBehaviorSimulator.human_type(page, "input", "text")
```

#### Warm-Up («прогулка» по сайту)

```python
# Перед ставкой бот «гуляет» по сайту 10 секунд:
# - Скроллит страницу
# - Делает hover по элементам
# - Кликает по безопасным ссылкам
# - Делает паузы

await HumanBehaviorSimulator.warm_up(page, duration_seconds=10)
```

### Полная последовательность ставки

```python
async def place_bet_human_like(bot, config):
    # 1. Warm-up перед входом
    await HumanBehaviorSimulator.warm_up(bot.page, 5)
    
    # 2. Логин с human-like вводом
    await HumanBehaviorSimulator.human_type(page, "input[user]", username)
    await HumanBehaviorSimulator.human_type(page, "input[pass]", password)
    await HumanBehaviorSimulator.human_click(page, "button.login")
    
    # 3. Переход к событию
    await bot._navigate_to_event(config.event_id)
    await HumanBehaviorSimulator.human_pause(1.5)  # «осмотр»
    
    # 4. Выбор рынка
    await HumanBehaviorSimulator.human_click(page, f"button[data-odds='{selection}']")
    await HumanBehaviorSimulator.human_pause(2.0)  # «обдумывание»
    
    # 5. Ввод суммы
    await HumanBehaviorSimulator.human_type(page, "input.stake", str(stake))
    await HumanBehaviorSimulator.human_pause(1.5)  # «проверка»
    
    # 6. Финальная пауза перед подтверждением
    await HumanBehaviorSimulator.human_pause(1.0)
    
    # 7. Подтверждение
    await HumanBehaviorSimulator.human_click(page, "button.confirm")
```

---

## 4. Global ID Mapping

### Зачем нужно?
Levenshtein может ошибаться:
- «Спартак II» vs «Спартак» — разные команды
- «Man Utd» vs «Manchester United» — одна команда

### Решение: Внешние API

#### BetsAPI интеграция (пример)

```python
import httpx

class BetsAPI:
    """Интеграция с BetsAPI для глобальных ID"""
    
    BASE_URL = "https://api.betsapi.com/v1"
    
    def __init__(self, api_token: str):
        self.token = api_token
        self.client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            params={"token": self.token}
        )
    
    async def search_event(self, home_team: str, away_team: str, sport_id: int = 1):
        """Поиск события по командам"""
        response = await self.client.get(
            "/search_events",
            params={
                "home_team": home_team,
                "away_team": away_team,
                "sport_id": sport_id
            }
        )
        data = response.json()
        if data.get("success"):
            return data["results"]
        return None
    
    async def get_event_by_id(self, event_id: str):
        """Получение события по ID"""
        response = await self.client.get(f"/event/{event_id}")
        return response.json()
```

#### Использование в сканере

```python
from backend.external import BetsAPI

bets_api = BetsAPI(api_token="your_token")

# Получение глобального ID
async def get_global_id(home: str, away: str, start_time: datetime):
    events = await bets_api.search_event(home, away)
    
    if events:
        # Выбор лучшего совпадения по времени
        for event in events:
            event_time = datetime.fromtimestamp(int(event["time"]))
            if abs((event_time - start_time).total_seconds()) < 3600:  # ±1 час
                return event["id"]  # Глобальный ID
    
    return None

# Сравнение событий по глобальному ID
async def events_are_same(event1, event2):
    id1 = await get_global_id(event1.home_team, event1.away_team, event1.start_time)
    id2 = await get_global_id(event2.home_team, event2.away_team, event2.start_time)
    
    return id1 == id2 if id1 and id2 else False
```

---

## 5. Telegram Notifications

### Зачем нужно?
- Мгновенные уведомления о вилках
- Отчеты о размещенных ставках
- Daily report с ROI

### Настройка: `backend/notifications/telegram_bot.py`

```python
from backend.notifications import TelegramConfig, NotificationManager

# Конфигурация
config = TelegramConfig(
    token="YOUR_BOT_TOKEN",  # от @BotFather
    chat_id="YOUR_CHAT_ID"   # ваш ID или ID канала
)

# Менеджер
notifier = NotificationManager(config)
await notifier.initialize()

# Уведомление о вилке
fork_data = {
    "sport": "Футбол",
    "league": "Premier League",
    "home_team": "Man Utd",
    "away_team": "Liverpool",
    "start_time": "20.03.2026 15:00",
    "total_profit": 2.34,
    "market_type": "1X2",
    "confidence": 0.95,
    "legs": [
        {"bookmaker": "marathon", "selection": "1", "odds": 2.85, "stake_percent": 45.2},
        {"bookmaker": "pinnacle", "selection": "X", "odds": 3.40, "stake_percent": 32.1},
        {"bookmaker": "pinnacle", "selection": "2", "odds": 2.90, "stake_percent": 22.7}
    ],
    "warning": ""
}

await notifier.notify_fork(fork_data)

# Уведомление о ставке
bet_data = {
    "bookmaker": "marathon",
    "event": "Man Utd vs Liverpool",
    "selection": "1",
    "odds": 2.85,
    "stake": 5000
}

await notifier.notify_bet(bet_data)

# Daily report
await notifier.send_daily_report({
    "total_forks": 45,
    "placed_bets": 12,
    "total_profit": 3450.00,
    "roi": 2.3
})
```

### Получение Chat ID

1. Откройте @userinfobot в Telegram
2. Нажмите Start
3. Бот вернет ваш `Id`

### Получение Token

1. Откройте @BotFather
2. `/newbot`
3. Введите имя и username бота
4. Скопируйте токен

---

## 6. Multi-Tab Dashboard

### Зачем нужно?
Видеть 4-6 БК одновременно в реальном времени.

### Реализация в Electron

```javascript
// desktop/renderer/multi-tab.html
<div class="tabs-grid" style="grid-template-columns: repeat(2, 1fr);">
    <webview id="tab1" src="https://marathonbet.ru" class="tab"></webview>
    <webview id="tab2" src="https://fonbet.ru" class="tab"></webview>
    <webview id="tab3" src="https://olimp.ru" class="tab"></webview>
    <webview id="tab4" src="https://pinnacle.com" class="tab"></webview>
</div>

<style>
.tabs-grid {
    display: grid;
    gap: 5px;
    height: calc(100vh - 100px);
}

.tab {
    width: 100%;
    height: 100%;
    border: 1px solid #333;
}
</style>
```

### Управление табами из main.js

```javascript
const { BrowserView } = require('electron');

class MultiTabManager {
    constructor(window) {
        this.window = window;
        this.views = [];
    }
    
    addTab(url, x, y, width, height) {
        const view = new BrowserView({
            webPreferences: {
                nodeIntegration: false,
                contextIsolation: true
            }
        });
        
        this.window.setBrowserView(view);
        view.setBounds({ x, y, width, height });
        view.webContents.loadURL(url);
        
        this.views.push(view);
        return view;
    }
    
    arrangeGrid(rows, cols) {
        const { width, height } = this.window.getBounds();
        const tabWidth = width / cols;
        const tabHeight = height / rows;
        
        this.views.forEach((view, i) => {
            const row = Math.floor(i / cols);
            const col = i % cols;
            view.setBounds({
                x: col * tabWidth,
                y: row * tabHeight,
                width: tabWidth,
                height: tabHeight
            });
        });
    }
}

// Использование
const tabManager = new MultiTabManager(mainWindow);
tabManager.addTab('https://marathonbet.ru', 0, 0, 600, 400);
tabManager.addTab('https://fonbet.ru', 600, 0, 600, 400);
tabManager.arrangeGrid(2, 2);  // 2x2 сетка
```

---

## 7. Archives & Statistics

### Зачем нужно?
- Анализ ROI по БК
- Какие вилки чаще срабатывают
- История ставок

### Схема базы данных (SQLite)

```sql
-- Архив вилок
CREATE TABLE forks_archive (
    id TEXT PRIMARY KEY,
    sport TEXT,
    league TEXT,
    home_team TEXT,
    away_team TEXT,
    start_time DATETIME,
    market_type TEXT,
    total_profit REAL,
    confidence REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Ноги вилок
CREATE TABLE fork_legs (
    fork_id TEXT,
    bookmaker TEXT,
    selection TEXT,
    odds REAL,
    stake_percent REAL,
    FOREIGN KEY (fork_id) REFERENCES forks_archive(id)
);

-- История ставок
CREATE TABLE bets_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fork_id TEXT,
    bookmaker TEXT,
    event TEXT,
    selection TEXT,
    odds REAL,
    stake REAL,
    profit REAL,
    status TEXT,  -- placed, won, lost, void
    placed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (fork_id) REFERENCES forks_archive(id)
);

-- Статистика БК
CREATE TABLE bookmaker_stats (
    bookmaker TEXT PRIMARY KEY,
    total_forks INTEGER,
    total_bets INTEGER,
    won_bets INTEGER,
    total_profit REAL,
    roi REAL,
    last_updated DATETIME
);
```

### Запросы для аналитики

```python
import sqlite3

conn = sqlite3.connect("vilki_stats.db")
cursor = conn.cursor()

# ROI по БК
cursor.execute("""
    SELECT bookmaker, 
           COUNT(*) as total_bets,
           SUM(profit) as total_profit,
           (SUM(profit) / SUM(stake)) * 100 as roi
    FROM bets_history
    GROUP BY bookmaker
    ORDER BY roi DESC
""")

# Лучшие рынки по доходности
cursor.execute("""
    SELECT market_type,
           AVG(total_profit) as avg_profit,
           COUNT(*) as count
    FROM forks_archive
    GROUP BY market_type
    ORDER BY avg_profit DESC
""")

# Вилки за период
cursor.execute("""
    SELECT DATE(created_at) as date,
           COUNT(*) as forks_count,
           AVG(total_profit) as avg_profit
    FROM forks_archive
    WHERE created_at >= date('now', '-30 days')
    GROUP BY DATE(created_at)
""")
```

---

## 🎯 Итоговая архитектура

```
┌────────────────────────────────────────────────────────────┐
│                  Desktop Client (Electron)                 │
│  ┌────────────┐  ┌────────────┐  ┌──────────────────────┐ │
│  │  Dashboard │  │  Multi-Tab │  │  Settings & Config   │ │
│  └────────────┘  └────────────┘  └──────────────────────┘ │
│  ┌────────────────────────────────────────────────────────┐│
│  │           Betting Bot + HumanBehaviorSimulator         ││
│  └────────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────────┘
                            ↕
┌────────────────────────────────────────────────────────────┐
│                   Backend (Python)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │  Anti-Detect │  │ Proxy Manager│  │  Notifications   │ │
│  │  Fingerprint │  │  Geo-Match   │  │    Telegram      │ │
│  └──────────────┘  └──────────────┘  └──────────────────┘ │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │   Parsers    │  │   Mapping    │  │     Engine       │ │
│  │  + BetsAPI   │  │  + Global ID │  │  + Statistics    │ │
│  └──────────────┘  └──────────────┘  └──────────────────┘ │
└────────────────────────────────────────────────────────────┘
```

---

## 📝 Чеклист перед запуском

- [ ] Настроить антидетект профили для каждой БК
- [ ] Купить резидентские прокси (1 аккаунт = 1 прокси)
- [ ] Привязать прокси к аккаунтам (Geo-Match)
- [ ] Включить Human-Like поведение
- [ ] Настроить Telegram бота
- [ ] Протестировать на небольших суммах
- [ ] Включить логирование и архивирование

---

**Удачи в арбитраже! 🍀**
