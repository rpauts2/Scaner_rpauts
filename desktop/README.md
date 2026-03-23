# Инструкция по запуску Desktop клиента

## Требования

- Node.js 18+
- Python 3.10+
- Все зависимости backend'а

## Установка

### 1. Установка зависимостей Node.js

```bash
cd desktop
npm install
```

### 2. Запуск в режиме разработки

```bash
# Из папки desktop
npm start

# Или с дев-тулами
npm run dev
```

### 3. Сборка релизной версии

**Windows:**
```bash
npm run build:win
```

**Linux:**
```bash
npm run build:linux
```

Собранный файл появится в папке `desktop/dist/`

## Структура Desktop приложения

```
desktop/
├── main.js              # Главный процесс Electron
├── preload.js           # Preload скрипт (мост)
├── package.json         # Зависимости и скрипты
├── renderer/            # UI приложение
│   ├── index.html       # Главный HTML
│   ├── styles.css       # Стили
│   └── app.js           # Логика интерфейса
└── bot/                 # Модуль авто-беттинга
    ├── betting_bot.py   # Бот для ставок
    └── __init__.py
```

## Функционал

### Дашборд
- Статус сканера (Онлайн/Офлайн)
- Количество найденных вилок
- Статистика по Live/Prematch
- Лучшие вилки

### Вкладка «Вилки»
- Фильтрация по виду спорта
- Фильтрация по рынку (1X2, Тоталы, Форы)
- Фильтр по минимальной доходности
- Только Live события

### Настройки
- Минимальная доходность
- Интервал обновления
- Выбор букмекеров
- Настройки авто-беттинга

### Логи
- Просмотр логов в реальном времени
- Фильтрация по уровню (INFO, WARNING, ERROR)
- Очистка и экспорт логов

## Интеграция с backend

Desktop клиент использует IPC (Inter-Process Communication) для связи с Python backend:

```javascript
// Запуск сканера
await window.electronAPI.startScanner();

// Остановка
await window.electronAPI.stopScanner();

// Получение статуса
const status = await window.electronAPI.getStatus();

// Простановка ставки
await window.electronAPI.placeBet(forkData);
```

## Авто-беттинг

Для включения автоматической простановки:

1. Откройте настройки
2. Включите «Автоматическая простановка»
3. Настройте параметры:
   - Антидетект режим
   - Эмуляция мыши
   - Максимальная сумма ставки

### Настройка селекторов БК

В файле `desktop/bot/betting_bot.py` отредактируйте `BOOKMAKER_SELECTORS`:

```python
BOOKMAKER_SELECTORS = {
    "marathon": {
        "login_url": "https://www.marathonbet.ru/ru/login",
        "bet_slip": ".betslip",
        "stake_input": ".stake-input",
        "place_bet_btn": ".place-bet-btn"
    },
    # Добавьте другие БК
}
```

## Антидетект режим

При включенном антидетекте:

- Подменяется User-Agent
- Скрывается webdriver
- Эмулируется реальное движение мыши
- Случайные задержки между действиями
- Уникальный fingerprint для каждой сессии

## Отладка

### Логи Electron

В режиме разработки (`npm run dev`) откройте DevTools:
```
Ctrl+Shift+I (Windows)
Cmd+Option+I (macOS)
```

### Логи Python

Python логи выводятся в:
- Консоль приложения
- Файл `logs/scanner_YYYY-MM-DD.log`

## Возможные проблемы

### «Backend не запущен»
Проверьте что Python и зависимости установлены:
```bash
pip install -r requirements.txt
```

### «Не удалось подключиться к Redis»
Запустите Redis:
```bash
# Windows (если установлен как служба)
net start Redis

# Docker
docker run -d -p 6379:6379 redis:latest
```

### «Playwright не найден»
Установите браузеры Playwright:
```bash
playwright install chromium
```

## Сборка standalone версии

Для создания исполняемого файла без необходимости установки Node.js:

```bash
npm run build
```

Файлы появятся в `desktop/dist/`:
- **Windows**: `.exe` установщик
- **Linux**: `.AppImage`

## Обновление

```bash
git pull
npm install
pip install -r requirements.txt
```
