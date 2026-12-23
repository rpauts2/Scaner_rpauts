# 👻 GHOST IMPERIUM v1.0 - PRODUCTION READY

## 🎯 ОПИСАНИЕ

**GHOST IMPERIUM** - профессиональная система для автоматизации ставок на спорт с использованием вилок (surebets). Система включает:

- 🔍 **Сканер вилок** - автоматический поиск выгодных ставок
- 💰 **Система бонусов** - оптимизированный отыгрыш бонусов букмекеров
- 👥 **Управление аккаунтами** - безопасное хранение и авторизация
- 📊 **Аналитика** - отслеживание профита и статистики
- 🖥️ **Премиум UI** - современный интерфейс

## 🚀 БЫСТРЫЙ СТАРТ

### Шаг 1: Установка

```bash
# Запустите скрипт установки
setup_production.bat
```

Или вручную:

```bash
# Создайте виртуальное окружение
python -m venv ghost_env

# Активируйте окружение
# Windows:
ghost_env\Scripts\activate.bat
# Linux/Mac:
source ghost_env/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Установите браузеры Playwright
playwright install chromium
```

### Шаг 2: Запуск

```bash
# Способ 1: Запуск через API сервер + UI
# Терминал 1:
python backend/api_server.py

# Терминал 2:
python premium_ui.py

# Способ 2: Использование быстрого запуска
START.bat
```

### Шаг 3: Сборка EXE (опционально)

```bash
python build_exe.py
```

## 📁 СТРУКТУРА ПРОЕКТА

```
GHOST_IMPERIUM/
├── backend/
│   ├── __init__.py
│   ├── api_server.py          # Flask API сервер
│   ├── main.py                # Главный сканер
│   ├── config.py              # Конфигурация
│   ├── settings_manager.py    # Менеджер настроек
│   ├── bonus/                 # Система бонусов
│   │   ├── __init__.py
│   │   ├── optimized_bonus_system.py  # Оптимизированная система
│   │   ├── bonus_api.py       # API для бонусов
│   │   ├── bonus_hunter.py    # Охотник за бонусами
│   │   ├── bonus_hunt_2.py    # Версия 2.0
│   │   ├── bonus_hunt_3.py    # Версия 3.0
│   │   └── wagering_engine.py # Движок отыгрыша
│   └── storage/
│       └── forks_history.py   # История вилок
├── data/
│   ├── accounts.json          # Аккаунты (зашифрованы)
│   ├── .key                   # Ключ шифрования
│   ├── logs/                  # Логи системы
│   └── sessions/              # Сессии
├── gui/
│   ├── app.html               # Веб-интерфейс
│   └── icon.ico               # Иконка приложения
├── premium_ui.py              # Основной UI (CustomTkinter)
├── simple_ui.py               # Упрощенный UI
├── account_manager.py         # Менеджер аккаунтов
├── test_auth.py               # Тест авторизации
├── requirements.txt           # Зависимости
├── setup_production.bat       # Скрипт установки
├── build_exe.py               # Сборка EXE
├── installer.nsi              # NSIS установщик
├── START.bat                  # Быстрый запуск
└── RUN_SYSTEM.bat             # Запуск системы
```

## 🔧 КОНФИГУРАЦИЯ

### Переменные окружения (.env)

```env
FLASK_ENV=production
API_HOST=0.0.0.0
API_PORT=5000
LOG_LEVEL=INFO
```

### Настройки API

API сервер доступен по адресу: `http://localhost:5000/api`

**Основные endpoints:**

- `GET /api/health` - Проверка здоровья
- `GET /api/status` - Статус системы
- `POST /api/start` - Запуск сканера
- `POST /api/stop` - Остановка сканера
- `GET /api/forks` - Список вилок
- `GET /api/accounts` - Список аккаунтов
- `POST /api/accounts/login` - Авторизация аккаунта
- `GET /api/bonus/database` - База бонусов
- `POST /api/bonus/optimize` - Оптимизация плана

## 💰 СИСТЕМА БОНУСОВ

### Поддерживаемые букмекеры

| Букмекер | Макс. Бонус | Вейджер | EV | ROI | Сложность |
|-----------|-------------|---------|-----|-----|-----------|
| Olimp | 20,000₽ | 1.0x | 17,000₽ | 340% | Easy |
| VkBet | 5,000₽ | 1.0x | 4,500₽ | 900% | Easy |
| Pinnacle | 5,000₽ | 3.0x | 4,000₽ | 80% | Medium |
| BetBoom | 15,000₽ | 4.0x | 11,250₽ | 112% | Medium |
| Marathon | 10,000₽ | 5.0x | 7,500₽ | 75% | Medium |
| Fonbet | 15,000₽ | 6.0x | 10,500₽ | 70% | Medium |
| BetWinner | 15,000₽ | 5.0x | 9,750₽ | 65% | Medium |
| 1xBet | 20,000₽ | 5.0x | 12,000₽ | 60% | Hard |

### Использование API бонусов

```python
from backend.bonus.optimized_bonus_system import bonus_optimizer, session_manager

# Получение оптимального плана
plan = bonus_optimizer.calculate_optimal_plan(
    total_budget=100000,
    existing_balances={"olimp": 5000},
    risk_level="medium"
)

# Создание сессии отыгрыша
session = session_manager.create_session(
    user_id="user123",
    bookmaker="olimp",
    deposit_amount=10000
)

# Получение быстрых рекомендаций
recommendations = bonus_optimizer.get_quick_recommendations(
    budget=50000,
    count=5
)
```

## 🔐 БЕЗОПАСНОСТЬ

### Шифрование

- Пароли аккаунтов шифруются с использованием **Fernet** (AES-128)
- Ключ хранится в `data/.key`
- Данные аккаунтов в `data/accounts.json` зашифрованы

### Рекомендации

1. **Никогда не передавайте `data/.key`**
2. **Используйте прокси** для анонимности
3. **Регулярно меняйте пароли** аккаунтов
4. **Не используйте основные аккаунты** букмекеров

## 📊 API ДОКУМЕНТАЦИЯ

### Bonus API Endpoints

#### GET /api/bonus/health
Проверка работоспособности бонусной системы

**Response:**
```json
{
  "success": true,
  "status": "online",
  "system": "Optimized Bonus System v5.0",
  "total_bonuses": 8,
  "active_sessions": 0
}
```

#### GET /api/bonus/database
Получение полной базы данных бонусов

**Response:**
```json
{
  "success": true,
  "bonuses": [...],
  "total": 8
}
```

#### POST /api/bonus/optimize
Расчет оптимального плана отыгрыша

**Request:**
```json
{
  "budget": 100000,
  "existing_balances": {"olimp": 5000, "marathon": 0},
  "risk_level": "medium"
}
```

**Response:**
```json
{
  "success": true,
  "plan": {
    "total_budget": 100000,
    "risk_level": "medium",
    "bookmakers": [...],
    "total_deposit_needed": 95000,
    "total_bonus": 80000,
    "total_ev": 64000,
    "total_roi": 67.37
  }
}
```

#### POST /api/bonus/sessions/create
Создание новой сессии отыгрыша

**Request:**
```json
{
  "user_id": "user123",
  "bookmaker": "olimp",
  "deposit_amount": 10000
}
```

**Response:**
```json
{
  "success": true,
  "session": {
    "session_id": "user123_olimp_20260324_123456",
    "bookmaker": "olimp",
    "bonus_name": "Приветственный фрибет 100%",
    "status": "active",
    "deposit_amount": 10000,
    "bonus_amount": 10000,
    "current_balance": 20000,
    "required_turnover": 10000,
    "wagering_progress": 0,
    "days_remaining": 10
  }
}
```

#### GET /api/bonus/sessions?user_id=user123
Получение всех сессий пользователя

**Response:**
```json
{
  "success": true,
  "sessions": [...]
}
```

#### POST /api/bonus/sessions/{session_id}/bet
Запись ставки в историю сессии

**Request:**
```json
{
  "bet_data": {
    "bet_type": "single",
    "stake": 1000,
    "odds": 1.85,
    "potential_win": 1850
  },
  "won": true
}
```

#### POST /api/bonus/calculator/turnover
Расчет необходимого оборота для отыгрыша

**Request:**
```json
{
  "bookmaker": "olimp",
  "bonus_amount": 10000,
  "deposit_amount": 10000
}
```

**Response:**
```json
{
  "success": true,
  "calculation": {
    "bookmaker": "olimp",
    "bonus_amount": 10000,
    "deposit_amount": 10000,
    "wagering_multiplier": 1.0,
    "wagering_base": "bonus",
    "required_turnover": 10000,
    "optimal_stake": 1000,
    "estimated_bets": 10,
    "min_odds": 1.5,
    "allowed_bet_types": ["single"]
  }
}
```

## 🛠️ РАЗРАБОТКА

### Запуск в режиме разработки

```bash
# Включите отладочный режим
export FLASK_ENV=development
export FLASK_DEBUG=1

# Запустите сервер
python backend/api_server.py
```

### Тестирование

```bash
# Тест авторизации
python test_auth.py

# Тест бонусной системы
python -c "from backend.bonus.optimized_bonus_system import bonus_db; print(bonus_db.get_all_bonuses())"

# Тест API
curl http://localhost:5000/api/health
```

### Логи

Логи сохраняются в:
- `data/logs/` - основные логи
- `data/sessions/` - логи сессий
- `data/debug/` - отладочные скриншоты

## 📦 СБОРКА EXE

### Автоматическая сборка

```bash
python build_exe.py
```

### Ручная сборка

```bash
# Установите PyInstaller
pip install pyinstaller

# Создайте spec файл
pyi-makespec --onefile --windowed premium_ui.py

# Соберите EXE
pyinstaller ghost_imperium.spec
```

### Установщик (NSIS)

После сборки EXE создайте установщик:

1. Установите NSIS: https://nsis.sourceforge.io/
2. Запустите `installer.nsi`
3. Получите `GHOST_IMPERIUM_PRO_Installer.exe`

## 🐛 УСТРАНЕНИЕ НЕПОЛАДОК

### Проблема: Не запускается API сервер

**Решение:**
```bash
# Проверьте порт
netstat -ano | findstr :5000

# Измените порт в .env
API_PORT=5001

# Перезапустите сервер
python backend/api_server.py
```

### Проблема: Playwright не работает

**Решение:**
```bash
# Переустановите Playwright
pip uninstall playwright
pip install playwright
playwright install chromium
```

### Проблема: Модуль не найден

**Решение:**
```bash
# Проверьте PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Или добавьте в скрипт
import sys
sys.path.insert(0, '.')
```

### Проблема: Ошибка шифрования

**Решение:**
```bash
# Удалите старый ключ
rm data/.key

# Перезапустите приложение - новый ключ сгенерируется автоматически
python account_manager.py
```

## 📞 ПОДДЕРЖКА

### Документация

- API документация: `http://localhost:5000/api/health`
- Логи: `data/logs/`
- Конфигурация: `.env`

### Сообщения об ошибках

При создании отчета об ошибке включите:
1. Версию Python: `python --version`
2. Версию ОС: `systeminfo` (Windows) или `uname -a` (Linux)
3. Логи ошибок из `data/logs/`
4. Скриншот ошибки

## 📄 ЛИЦЕНЗИЯ

Это программное обеспечение предоставляется "как есть" без каких-либо гарантий. Использование на свой страх и риск.

## 🔄 ОБНОВЛЕНИЯ

### Текущая версия: 1.0.0

**Что нового:**
- ✅ Оптимизированная система бонусов v5.0
- ✅ Полная интеграция с API
- ✅ Безопасное шифрование аккаунтов
- ✅ Премиум UI с анимациями
- ✅ Автоматическая сборка EXE
- ✅ Полная документация

### Планируемые обновления

- 🔄 Интеграция с дополнительными букмекерами
- 🔄 Мобильное приложение
- 🔄 Облачная синхронизация
- 🔄 AI-оптимизация ставок

---

**👻 GHOST IMPERIUM v1.0 - Готов к production!**