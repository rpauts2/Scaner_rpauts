# 🚀 БЫСТРЫЙ СТАРТ — GHOST IMPERIUM

## 5 минут до запуска

### Шаг 1: Установка зависимостей (2 мин)

```bash
# Python зависимости
pip install -r requirements.txt

# Playwright браузеры
playwright install chromium
playwright install-deps chromium

# Node.js (для Desktop UI)
cd desktop
npm install
```

### Шаг 2: Настройка конфигурации (1 мин)

Создай файл `.env` в корне проекта:

```bash
# Telegram Bot (от @BotFather)
TELEGRAM_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_CHAT_ID=123456789

# Captcha Solver
TWOCAPTCHA_KEY=your_2captcha_api_key

# Redis (опционально)
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Шаг 3: Конфигурация системы (1 мин)

Отредактируй `config.ini`:

```ini
[server]
min_profitability = 1.5
update_interval = 1.0

[bankroll]
kelly_fraction = 0.25      # Quarter-Kelly (безопасно)
min_stake = 100
max_stake_percent = 5.0

[antipattern]
dummy_bets_per_day = 1
max_bets_per_hour = 15
active_hours = 8,23

[parsers]
enabled = ["pinnacle", "marathon"]
```

### Шаг 4: Запуск Redis (30 сек)

```bash
# Docker
docker run -d -p 6379:6379 redis:latest

# Или нативный (если установлен)
redis-server
```

### Шаг 5: Запуск системы (30 сек)

```bash
# Backend (основной сканер)
python backend/main_controller.py

# Dashboard (мониторинг, в новом терминале)
streamlit run dashboard.py

# Desktop UI (в новом терминале)
cd desktop && npm start
```

---

## 🎯 Режимы работы

### Stealth (По умолчанию)
```ini
kelly_fraction = 0.15
dummy_bets_per_day = 2
max_bets_per_hour = 10
```
**Для:** Долгой работы аккаунтов (месяцы)

### Hybrid
```ini
kelly_fraction = 0.25
dummy_bets_per_day = 1
max_bets_per_hour = 15
```
**Для:** Баланса между профитом и скрытностью

### Aggressive
```ini
kelly_fraction = 0.5
dummy_bets_per_day = 0
max_bets_per_hour = 30
```
**Для:** Быстрого заработка (аккаунты живут 1-3 дня)

---

## 📊 Мониторинг

### Telegram команды

Отправь боту:
- `/start` — Запуск
- `/status` — Текущий статус
- `/panic` — Экстренная остановка
- `/accounts` — Список аккаунтов
- `/withdraw` — Рекомендации по выводу

### Dashboard

Открой в браузере: `http://localhost:8501`

Видишь:
- Общий банк и ROI
- Статистику по БК
- Графики прибыли
- Алерты

---

## 🔧 Первая настройка

### 1. Добавление БК

В `config.ini`:
```ini
[bookmakers]
marathon = 50000
pinnacle = 50000
fonbet = 30000
```

### 2. Настройка прокси (опционально)

Создай `proxies.json`:
```json
{
  "marathon": {
    "host": "123.45.67.89",
    "port": 8080,
    "username": "user",
    "password": "pass",
    "country": "RU",
    "city": "Moscow"
  }
}
```

### 3. Прогрев аккаунтов

Первые 3 дня система работает в режиме прогрева:
- Ставки по 100-500₽
- Dummy-ставки для имитации
- Только коридоры >3%

---

## ⚠️ Важно!

### Перед запуском на реальные деньги:

1. **Тестовый прогон** — запусти на минимальных ставках (100₽)
2. **Проверь логи** — убедись, что нет ошибок
3. **Мониторь 24 часа** — первые сутки требуют внимания

### Критические метрики:

| Метрика | Норма | Критично |
|---------|-------|----------|
| Captcha success | ≥80% | <60% 🔴 |
| Bet success | ≥90% | <70% 🔴 |
| ROI | 1-5% | <0% 🔴 |

---

## 🛑 Аварийная остановка

```bash
# Ctrl+C в терминале с backend

# Или Telegram команда
/panic
```

---

## 📚 Полная документация

- [`MASTER_README.md`](MASTER_README.md) — Главная инструкция
- [`GHOST_IMPERIUM.md`](GHOST_IMPERIUM.md) — Коридоры + Dummy Bets
- [`DEPLOYMENT_CHECKLIST.md`](DEPLOYMENT_CHECKLIST.md) — Полный чеклист
- [`FINAL_BOSS.md`](FINAL_BOSS.md) — Автономность

---

## 💡 Советы на старт

1. **Недели 1-2:** Stealth режим, ставки 100-500₽
2. **Недели 3-4:** Hybrid режим, ставки 500-2000₽
3. **Месяц 2+:** Полный режим, ставки 2000-10000₽

**Помни:** Тише едешь — дальше будешь! 🍀

---

**Удачи в поле! 👻💰**
