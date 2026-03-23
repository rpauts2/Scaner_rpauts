# 📅 ДЕНЬ 2: LIVE ВИЛКИ

## 🎯 ЗАДАЧИ НА СЕГОДНЯ:

### 1. The Odds API интеграция
### 2. BetsAPI интеграция
### 3. Парсинг LIVE событий
### 4. Обновление каждые 5 секунд
### 5. UI как в forking

---

## 📊 ОРИЕНТИР НА FORKING:

### Что нравится в forking:
```
✅ Чистый UI
✅ Быстрое обновление
✅ LIVE вилки в реальном времени
✅ Фильтры по видам спорта
✅ Показывает время жизни вилки
✅ Звуковые уведомления
```

### Что реализуем:
```
✅ LIVE лента вилок
✅ Обновление в реальном времени
✅ Счетчик времени жизни
✅ Быстрые фильтры
✅ Компактный вид
```

---

## 🔧 ЧТО УЖЕ СОЗДАНО:

**Файл:** `backend/parsers/live_parser.py`

**Функционал:**
```python
✅ Парсинг LIVE событий
✅ The Odds API поддержка
✅ BetsAPI поддержка
✅ Поиск LIVE вилок
```

---

## 🚀 ИНТЕГРАЦИЯ THE ODDS API:

### 1. Создание парсера:

```python
# backend/parsers/the_odds_api.py

class TheOddsParser:
    """Парсер The Odds API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.the-odds-api.com/v4"
    
    async def get_live_odds(self, sport: str = "soccer") -> List[Dict]:
        """Получение LIVE коэффициентов"""
        
        url = f"{self.base_url}/sports/{sport}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": "eu",
            "markets": "h2h,totals,spreads",
            "oddsFormat": "decimal"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                data = await response.json()
                return self._parse_live_odds(data)
```

---

## 🎯 UI КАК В FORKING:

### 1. LIVE Лента вилок:

```python
# В desktop_app.py

def create_live_forks_page(self):
    """Страница LIVE вилок (как в forking)"""
    page = QWidget()
    layout = QVBoxLayout()
    
    # Верхняя панель с фильтрами
    top_panel = self._create_live_filters()
    layout.addWidget(top_panel)
    
    # LIVE лента
    self.live_forks_list = QListWidget()
    self.live_forks_list.setStyleSheet("""
        QListWidget {
            background: #1e1e1e;
            color: #ffffff;
            border: none;
        }
        QListWidget::item {
            padding: 10px;
            border-bottom: 1px solid #333;
        }
        QListWidget::item:selected {
            background: #00ff88;
            color: #000;
        }
    """)
    layout.addWidget(self.live_forks_list)
    
    # Статус
    self.live_status = QLabel("🔴 OFFLINE")
    self.live_status.setStyleSheet("color: #ff4444; font-weight: bold;")
    layout.addWidget(self.live_status)
    
    return page
```

### 2. LIVE Вилка (компактный вид):

```python
def create_live_fork_widget(self, fork: Dict) -> QWidget:
    """Создание виджета LIVE вилки"""
    widget = QWidget()
    layout = QHBoxLayout()
    
    # Спорт и лига
    sport_label = QLabel(f"⚽ {fork['league']}")
    sport_label.setStyleSheet("color: #00ff88; font-weight: bold;")
    layout.addWidget(sport_label)
    
    # Событие
    event_label = QLabel(f"{fork['home_team']} vs {fork['away_team']}")
    layout.addWidget(event_label)
    
    # Процент
    profit_label = QLabel(f"+{fork['profit']:.2f}%")
    profit_label.setStyleSheet("color: #00ff88; font-weight: bold;")
    layout.addWidget(profit_label)
    
    # Время жизни
    time_label = QLabel(f"⏱️ {fork['age']}с")
    layout.addWidget(time_label)
    
    # БК
    bk_label = QLabel(f"{fork['bookmakers']}")
    layout.addWidget(bk_label)
    
    widget.setLayout(layout)
    return widget
```

---

## ⚡ ОБНОВЛЕНИЕ В РЕАЛЬНОМ ВРЕМЕНИ:

### 1. Таймер обновления:

```python
# В __init__ метода MainWindow
self.live_update_timer = QTimer()
self.live_update_timer.timeout.connect(self.update_live_forks)
self.live_update_timer.start(5000)  # Каждые 5 секунд
```

### 2. Метод обновления:

```python
async def update_live_forks(self):
    """Обновление LIVE вилок"""
    try:
        # Получение LIVE событий
        live_events = await self.live_parser.get_live_events()
        
        # Поиск вилок
        live_forks = await self.live_parser.find_live_forks(live_events)
        
        # Обновление UI
        self.live_forks_list.clear()
        
        for fork in live_forks[:50]:  # Показываем топ 50
            widget = self.create_live_fork_widget(fork)
            self.live_forks_list.addItem(widget)
        
        # Статус
        self.live_status.setText(f"🟢 LIVE: {len(live_forks)} вилок")
        self.live_status.setStyleSheet("color: #00ff88;")
        
    except Exception as e:
        self.live_status.setText(f"🔴 ERROR: {e}")
        self.live_status.setStyleSheet("color: #ff4444;")
```

---

## 🎯 ФИЛЬТРЫ КАК В FORKING:

### Быстрые фильтры:

```python
def _create_live_filters(self):
    """Создание панели фильтров"""
    panel = QFrame()
    layout = QHBoxLayout()
    
    # Вид спорта
    sport_filter = QComboBox()
    sport_filter.addItems(["Все", "Футбол", "Теннис", "Хоккей", "Баскетбол"])
    sport_filter.currentTextChanged.connect(self.filter_live_forks)
    layout.addWidget(QLabel("Спорт:"))
    layout.addWidget(sport_filter)
    
    # Мин. процент
    min_profit = QDoubleSpinBox()
    min_profit.setRange(0, 100)
    min_profit.setValue(1.0)
    min_profit.setSuffix(" %")
    min_profit.valueChanged.connect(self.filter_live_forks)
    layout.addWidget(QLabel("Мин. %:"))
    layout.addWidget(min_profit)
    
    # БК
    bk_filter = QComboBox()
    bk_filter.addItems(["Все", "marathon", "fonbet", "pinnacle"])
    layout.addWidget(QLabel("БК:"))
    layout.addWidget(bk_filter)
    
    # Кнопки
    refresh_btn = QPushButton("🔄")
    refresh_btn.setFixedWidth(40)
    refresh_btn.clicked.connect(self.update_live_forks)
    layout.addWidget(refresh_btn)
    
    panel.setLayout(layout)
    return panel
```

---

## 🔔 УВЕДОМЛЕНИЯ:

### Звуковое уведомление:

```python
def play_fork_sound(self, profit: float):
    """Звуковое уведомление о вилке"""
    if profit >= 3.0:
        # Высокий процент - важный звук
        self.sound_player.play("high_profit.wav")
    elif profit >= 1.5:
        # Средний процент
        self.sound_player.play("medium_profit.wav")
```

---

## 📊 МОНИТОРИНГ:

### Статус в реальном времени:

```python
# В статус баре
self.live_speed_label = QLabel("⚡ 5.2 сек")
self.live_forks_count = QLabel("📊 0 LIVE")
self.last_update = QLabel("🕐 --:--:--")
```

---

## 🎯 ИНТЕГРАЦИЯ В DESKTOP APP:

### 1. Добавить вкладку LIVE:

```python
# В create_navigation()
buttons = [
    ("📊", "Dashboard", 0),
    ("🔴 LIVE", "LIVE Вилки", 1),  # НОВАЯ ВКЛАДКА
    ("🎯", "Вилки", 2),
    ...
]
```

### 2. Создать страницу:

```python
# В create_content()
self.content_stack.addWidget(self.create_live_forks_page())
```

### 3. Запустить обновление:

```python
# В __init__
self.live_parser = LiveOddsParser(api_key=THE_ODDS_API_KEY)
self.live_update_timer = QTimer()
self.live_update_timer.timeout.connect(self.update_live_forks)
self.live_update_timer.start(5000)
```

---

## 📊 РЕЗУЛЬТАТ ДНЯ 2:

**Ожидаемый:**
```
✅ LIVE вилки находятся
✅ Обновляются каждые 5 секунд
✅ UI как в forking
✅ Фильтры работают
✅ Звуковые уведомления
✅ Статус в реальном времени
```

---

## 📅 СЛЕДУЮЩИЕ ШАГИ:

**День 3:** Авто-ставки  
**День 4:** Telegram бот  
**День 5:** Прокси + Anti-Detect  
**День 6:** Тестирование  
**День 7:** Production запуск  

---

**БРО, НАЧИНАЕМ ДЕНЬ 2!** 🚀

**GHOST IMPERIUM v1.0 - День 2**

*© 2026 Ghost Imperium Team*
