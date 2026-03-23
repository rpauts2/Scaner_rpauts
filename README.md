# Вилки Scanner — Высокоскоростной сканер арбитражных ситуаций

## 🚀 Описание

Профессиональный сканер вилок для спортивных ставок с прямой интеграцией с API букмекеров.

### Преимущества

- **Скорость**: Получение данных напрямую из JSON API (в 10-20 раз быстрее парсинга HTML)
- **Точность**: Алгоритм нечеткого сравнения для склейки событий
- **Безопасность**: Детектор ошибок и проверка правил букмекеров
- **Масштабируемость**: Redis для хранения данных в оперативной памяти

## 📋 Требования

- Python 3.10+
- Redis 6+
- Windows 10/11 или Linux

## 🔧 Установка

### 1. Установка Redis

**Windows:**
```bash
# Скачайте с https://github.com/microsoftarchive/redis/releases
# Или используйте Docker:
docker run -d -p 6379:6379 redis:latest
```

**Linux:**
```bash
sudo apt-get update
sudo apt-get install redis-server
sudo systemctl start redis
```

### 2. Установка зависимостей Python

```bash
cd backend
pip install -r requirements.txt
```

### 3. Настройка конфигурации

Отредактируйте `config.ini`:
```ini
[redis]
host = localhost
port = 6379

[server]
min_profitability = 1.0  # Минимальная доходность вилки (%)
update_interval = 1.0    # Частота обновления (сек)
```

## 🏃 Запуск

### Быстрый старт

```bash
cd backend
python main.py
```

### Пример вывода

```
12:30:45 | INFO     | backend:main:run_cycle - Запуск цикла сканирования...
12:30:46 | INFO     | backend:main:fetch_all_events - marathon: получено 145 событий
12:30:47 | INFO     | backend:main:fetch_all_events - pinnacle: получено 203 событий
12:30:47 | INFO     | backend:main:match_events - Сопоставлено матчей: 89
12:30:48 | INFO     | backend:main:find_forks - Найдено вилок: 5

============================================================
НАЙДЕНО ВИЛОК: 5
============================================================

🎯 Man Utd vs Liverpool
   Лига: Premier League
   Рынок: 1X2
   Доходность: 2.34%
   Уверенность: 0.95
   Ноги:
      • marathon: 1 @ 2.85 (45.2%)
      • pinnacle: X @ 3.40 (32.1%)
      • pinnacle: 2 @ 2.90 (22.7%)
```

## 📁 Структура проекта

```
backend/
├── main.py              # Точка входа
├── config.py            # Конфигурация
├── parsers/             # Парсеры букмекеров
│   ├── base.py          # Базовый класс
│   ├── marathon.py      # Marathonbet
│   └── pinnacle.py      # Pinnacle
├── mapping/             # Склейка событий
│   ├── matcher.py       # Нечеткое сравнение
│   └── normalizer.py    # Нормализация
├── engine/              # Математика
│   ├── calculator.py    # Расчет вилок
│   ├── detector.py      # Детектор ошибок
│   └── rules.py         # Правила БК
└── storage/             # Хранение
    └── redis_client.py  # Redis клиент
```

## ⚙️ Настройка

### Добавление нового букмекера

1. Создайте файл `backend/parsers/newbk.py`:
```python
from .base import BaseParser, Event, Odds

class NewBkParser(BaseParser):
    async def fetch_events(self) -> List[Event]:
        # Реализация
        pass
```

2. Добавьте в `config.ini`:
```ini
[parsers]
enabled = ["pinnacle", "marathon", "newbk"]
```

### Изменение порогов

В `backend/engine/calculator.py`:
```python
MIN_PROFIT = 1.0  # Минимальная доходность
MAX_PROFIT = 30.0  # Максимальная (для фильтрации ошибок)
```

## 🧪 Тестирование

```bash
cd backend
python -m pytest tests/
```

## 🛡️ Важные предупреждения

1. **API ключи**: Для Pinnacle требуется API ключ
2. **Лимиты**: Соблюдайте лимиты запросов к БК
3. **Правила**: Разные БК имеют разные правила расчета

## 📈 Roadmap

- [x] Базовые парсеры (Pinnacle, Marathon)
- [x] Матчинг событий
- [x] Поиск вилок 1X2
- [x] Детектор ошибок
- [x] Desktop клиент (Electron)
- [x] Авто-беттинг (базовый)
- [ ] Парсеры Fonbet, Olimp
- [ ] Telegram уведомления
- [ ] Мобильное приложение

## 📞 Поддержка

Логи сохраняются в `logs/scanner_YYYY-MM-DD.log`

## ⚠️ Дисклеймер

Использование сканера может нарушать правила букмекеров. Используйте на свой страх и риск.
