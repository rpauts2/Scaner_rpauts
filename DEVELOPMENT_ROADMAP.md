# 🚀 ПЛАН ДОРАБОТКИ ДО УРОВНЯ BETBURGER

## 📊 ЧТО УЖЕ СДЕЛАНО:

### ✅ Базовый функционал (85%):
```
✅ Dashboard
✅ Prematch вилки
✅ Аккаунты БК
✅ Прокси
✅ Настройки
✅ Группы аккаунтов
✅ Авторизация
✅ Запуск поиска
✅ Калькулятор вилок (отдельный файл)
```

### ✅ API ссылки:
```
✅ API_LINKS.md создан
✅ Все ссылки на API
✅ Цены и лимиты
✅ Рекомендации
```

---

## ❌ ЧТО НУЖНО ДОБАВИТЬ:

### Priority 1 (Критично):

#### 1. **LIVE Вилки** 🔴
**Файл:** `backend/parsers/live_parser.py`
**API:**
- The Odds API: `https://api.the-odds-api.com/v4/sports/{sport}/odds`
- BetsAPI: `https://api.betsapi.com/v1/inplay_events`

**Что делать:**
```python
# Парсинг LIVE событий
async def parse_live_events():
    # Запрос к API
    # Фильтрация live событий
    # Поиск вилок в реальном времени
```

#### 2. **Фильтры вилок** 🔴
**Файл:** `desktop_app.py` (метод `filter_forks`)
**Что добавить:**
- Фильтр по мин. %
- Фильтр по макс. %
- Фильтр по букмекерам
- Фильтр по видам спорта
- Поиск по событию

#### 3. **История вилок** 🔴
**Файл:** `backend/storage/database.py`
**Таблица:**
```sql
CREATE TABLE forks_history (
    id INTEGER PRIMARY KEY,
    fork_id TEXT,
    sport TEXT,
    league TEXT,
    home_team TEXT,
    away_team TEXT,
    profit REAL,
    status TEXT,
    created_at DATETIME
)
```

#### 4. **Статистика ROI** 🔴
**Файл:** `desktop_app.py` (вкладка "Статистика")
**Что показать:**
- График прибыли по дням
- ROI по букмекерам
- Win Rate
- Total Profit

---

### Priority 2 (Важно):

#### 5. **Value Bets** 🟠
**Файл:** `backend/engine/value_bets.py`
**API:**
- API-Football: `https://v3.football.api-sports.io/odds`
- SportMonks: `https://api.sportmonks.com/v3/football/odds`

**Формула:**
```python
value = (odds * probability) - 1
if value > 0:  # Value bet найден
```

#### 6. **Экспорт CSV/Excel** 🟠
**Файл:** `backend/export.py`
**Библиотеки:**
```python
import csv
import pandas as pd
```

#### 7. **Горячие клавиши** 🟠
**Файл:** `desktop_app.py`
**Клавиши:**
```
F5 - Обновить
Ctrl+F - Поиск
Ctrl+S - Сохранить
Ctrl+E - Экспорт
```

#### 8. **Избранные вилки** 🟠
**Файл:** `backend/storage/database.py`
**Таблица:**
```sql
CREATE TABLE favorites (
    id INTEGER PRIMARY KEY,
    fork_id TEXT,
    created_at DATETIME
)
```

---

### Priority 3 (Желательно):

#### 9. **Графики** 🟡
**Файл:** `desktop_app.py`
**Библиотеки:**
```python
import matplotlib.pyplot as plt
from PyQt6.QtWidgets import QGraphicsView
```

#### 10. **Темы оформления** 🟡
**Файл:** `desktop_app.py`
**Темы:**
- Dark (текущая)
- Light
- Blue
- Green

#### 11. **Push-уведомления** 🟡
**Файл:** `backend/notifications/push.py`
**Сервисы:**
- Telegram (уже есть)
- Email
- Desktop notifications

#### 12. **Мультиязычность** 🟡
**Файл:** `translations/`
**Языки:**
- Russian
- English
- Spanish
- Chinese

---

## 📅 ПЛАН ПО ДНЯМ:

### День 1: LIVE Вилки
- [ ] Подключение The Odds API
- [ ] Парсинг live событий
- [ ] Поиск вилок в реальном времени

### День 2: Фильтры + История
- [ ] Продвинутые фильтры
- [ ] Таблица истории
- [ ] Сохранение в БД

### День 3: Статистика
- [ ] График прибыли
- [ ] ROI по БК
- [ ] Win Rate

### День 4: Value Bets
- [ ] Формула value
- [ ] Подключение API
- [ ] Поиск value ставок

### День 5: Экспорт + Горячие клавиши
- [ ] CSV экспорт
- [ ] Excel экспорт
- [ ] Горячие клавиши

### День 6: Избранное + Графики
- [ ] Избранные вилки
- [ ] Графики matplotlib
- [ ] Визуализация

### День 7: Тестирование
- [ ] Тесты всех функций
- [ ] Исправление багов
- [ ] Оптимизация

---

## 🎯 ИТОГОВАЯ ГОТОВНОСТЬ:

**СЕЙЧАС:** 65%  
**ПОСЛЕ ДНЯ 1:** 75%  
**ПОСЛЕ ДНЯ 3:** 85%  
**ПОСЛЕ ДНЯ 7:** 95%  

**ДО УРОВНЯ BETBURGER:** 95% 🚀

---

**GHOST IMPERIUM v1.0**

*© 2026 Ghost Imperium Team*
