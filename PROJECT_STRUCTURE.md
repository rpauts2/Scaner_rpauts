# Структура проекта

```
вилки/
├── backend/                    # Серверная часть
│   ├── __init__.py
│   ├── config.py              # Конфигурация
│   ├── main.py                # Точка входа
│   │
│   ├── parsers/               # Парсеры букмекеров
│   │   ├── __init__.py
│   │   ├── base.py            # Базовый класс парсера
│   │   ├── pinnacle.py        # Pinnacle parser
│   │   ├── marathon.py        # Marathonbet parser
│   │   ├── fonbet.py          # Fonbet parser
│   │   └── olimp.py           # Olimp parser
│   │
│   ├── mapping/               # Склейка событий
│   │   ├── __init__.py
│   │   ├── matcher.py         # Нечеткое сравнение
│   │   └── normalizer.py      # Нормализация названий
│   │
│   ├── engine/                # Математический движок
│   │   ├── __init__.py
│   │   ├── calculator.py      # Расчет вилок
│   │   ├── detector.py        # Детектор ошибок
│   │   └── rules.py           # Проверка правил
│   │
│   └── storage/               # Хранение данных
│       ├── __init__.py
│       └── redis_client.py    # Redis клиент
│
├── desktop/                    # Desktop клиент
│   ├── package.json
│   ├── main.js                # Electron main process
│   ├── preload.js
│   ├── renderer/
│   │   ├── index.html
│   │   ├── styles.css
│   │   └── app.js
│   └── bot/                   # Авто-беттинг
│       ├── browser.py         # Управление браузером
│       ├── clicker.py         # Эмуляция кликов
│       └── fingerprint.py     # Антидетект
│
├── tests/                      # Тесты
│   ├── test_parsers.py
│   ├── test_mapping.py
│   └── test_engine.py
│
├── logs/                       # Логи
├── config.ini                  # Конфиг
├── requirements.txt            # Python зависимости
└── README.md                   # Документация
```
