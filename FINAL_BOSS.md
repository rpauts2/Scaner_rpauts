# 🏆 FINAL BOSS STAGE — Полная автономность

## Обзор

Этот этап превращает сканер в **полностью автономную систему**, которая работает 24/7 без участия человека.

---

## 📋 Модули Final Boss

### 1. OCR & Captcha Bypass ✅
**Файл**: `backend/captcha/solver.py`

**Поддерживаемые сервисы**:
- 2Captcha
- Anti-Captcha
- Capsolver

**Типы капч**:
- Text Captcha (изображение)
- reCAPTCHA v2
- reCAPTCHA v3
- hCaptcha
- FunCaptcha

**Использование**:

```python
from backend.captcha import CaptchaConfig, CaptchaSolver

# Конфигурация
config = CaptchaConfig(
    service="2captcha",  # или "anticaptcha", "capsolver"
    api_key="YOUR_API_KEY",
    timeout=120,
    max_retries=3
)

solver = CaptchaSolver(config)
await solver.initialize()

# Решение image капчи
with open("captcha.png", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

result = await solver.solve_image_captcha(image_data)
print(f"Решение: {result}")

# Решение reCAPTCHA v2
token = await solver.solve_recaptcha_v2(
    page_url="https://bookmaker.ru",
    site_key="6Lc..."  # site key рекапчи
)

# Применение токена
await page.evaluate(f"""
    document.getElementById('g-recaptcha-response').innerHTML = '{token}';
""")

# Статистика
stats = solver.get_stats()
# {"solved": 45, "failed": 3, "success_rate": 0.93, "total_cost": 15.5}
```

**Интеграция с BettingBot**:

```python
from desktop.bot import BettingBot
from backend.captcha import CaptchaSolver, CaptchaConfig

bot = BettingBot(anti_detect=True)
captcha_solver = CaptchaSolver(CaptchaConfig(service="2captcha", api_key="..."))

# При логине:
async def login_with_captcha(account):
    await bot.page.goto(login_url)
    
    # Проверка на капчу
    captcha_element = await bot.page.query_selector(".captcha-image")
    if captcha_element:
        # Извлечение изображения
        captcha_src = await captcha_element.get_attribute("src")
        
        # Решение через сервис
        solution = await captcha_solver.solve_image_captcha(captcha_src)
        
        # Ввод решения
        await bot.page.fill(".captcha-input", solution)
    
    # Продолжение логина
    await bot.page.click(".login-btn")
```

---

### 2. Smart Bankroll Manager ✅
**Файл**: `backend/bankroll/manager.py`

**Критерий Келли**:
```
f = (bp - q) / b
где:
    f = процент банка для ставки
    b = (odds - 1) — десятичный кэф минус 1
    p = вероятность победы
    q = (1 - p) — вероятность проигрыша
```

**Использование**:

```python
from backend.bankroll import SmartBankrollManager, KellyConfig

# Конфигурация
config = KellyConfig(
    kelly_fraction=0.25,      # Quarter-Kelly (консервативно)
    min_stake=100,            # Мин. ставка 100₽
    max_stake_percent=10.0,   # Макс. 10% от банка
    min_edge=1.0,             # Мин. преимущество 1%
    auto_rebalance=True       # Авто-ребалансировка
)

manager = SmartBankrollManager(config)

# Добавление БК с начальным банком
manager.add_bookmaker("marathon", initial_balance=50000)
manager.add_bookmaker("pinnacle", initial_balance=50000)
manager.add_bookmaker("fonbet", initial_balance=30000)

# Расчет ставки по Келли
stake = manager.calculate_kelly_stake(
    bookmaker="marathon",
    odds=2.85,
    win_probability=0.40  # 40% шанс победы
)
print(f"Рекомендуемая ставка: {stake}₽")

# Для вилки — расчет оптимальных ставок
fork_odds = [
    {"bookmaker": "marathon", "odds": 2.85, "probability": 0.40},
    {"bookmaker": "pinnacle", "odds": 3.40, "probability": 0.35}
]

stakes = manager.calculate_optimal_stakes(fork_odds)
# {"marathon": 2500, "pinnacle": 1800}

# Запись результата ставки
manager.record_bet(
    bookmaker="marathon",
    stake=2500,
    odds=2.85,
    won=True,
    profit=4625  # 2500 * 2.85 - 2500
)

# Депозит/вывод
manager.deposit("marathon", 10000)
manager.withdraw("pinnacle", 20000)  # Вывод прибыли

# Проверка рекомендаций по ребалансировке
recommendations = manager.get_rebalance_recommendations()
# [
#   {"type": "withdraw", "bookmaker": "pinnacle", "amount": 15000, "reason": "Дисбаланс +25%"},
#   {"type": "deposit", "bookmaker": "fonbet", "amount": 15000, "reason": "Дисбаланс -30%"}
# ]

# Статистика
stats = manager.get_stats()
# {
#   "total_bankroll": 130000,
#   "total_profit": 30000,
#   "overall_roi": 23.1,
#   "win_rate": 65.5,
#   "bookmakers": {...},
#   "alerts": [...],
#   "rebalance_recommendations": [...]
# }
```

**Интеграция со сканером**:

```python
from backend.bankroll import bankroll_manager

# При нахождении вилки:
async def place_fork_with_kelly(fork):
    stakes = bankroll_manager.calculate_optimal_stakes([
        {"bookmaker": leg.bookmaker, "odds": leg.odds, "probability": 1/leg.odds}
        for leg in fork.legs
    ])
    
    for leg in fork.legs:
        stake = stakes.get(leg.bookmaker, 0)
        if stake > 0:
            success = await bot.place_bet(BetConfig(
                bookmaker=leg.bookmaker,
                event_id=fork.id,
                market=fork.market_type,
                selection=leg.selection,
                odds=leg.odds,
                stake=stake
            ))
            
            if success:
                bankroll_manager.record_bet(
                    bookmaker=leg.bookmaker,
                    stake=stake,
                    odds=leg.odds,
                    won=False  # Будет обновлено позже
                )
```

---

### 3. Anti-Pattern Engine ✅
**Файл**: `backend/antipattern/engine.py`

**Симуляция человеческой активности**:
- ACTIVE — нормальная активность
- PASSIVE — вялый просмотр
- SLEEP — «сон» (ночь)
- BREAK — перерыв
- INTENSE — активная сессия

**Использование**:

```python
from backend.antipattern import AntiPatternEngine, ActivityConfig

# Конфигурация
config = ActivityConfig(
    min_bet_interval=180,      # Мин. 3 минуты между ставками
    max_bet_interval=900,      # Макс. 15 минут
    max_bets_per_hour=20,      # Лимит ставок в час
    max_bets_per_day=100,      # Лимит ставок в день
    active_hours=(8, 23),      # «Часы работы» 8:00-23:00
    lunch_break=(13, 14),      # Обед 13:00-14:00
    weekend_days=[6]           # Воскресенье — выходной
)

engine = AntiPatternEngine(config)

# Получение задержки до следующей ставки
delay = await engine.get_next_bet_delay()
print(f"Следующая ставка через: {delay/60:.1f} мин")

# Проверка состояния
state_info = engine.get_current_state_info()
# {
#   "state": "active",
#   "session_elapsed": 45.2,
#   "session_duration": 90,
#   "bets_in_session": 3,
#   "is_lunch_time": False,
#   "is_weekend": False
# }

# Решение о пропуске вилки
should_skip = engine.should_skip_bet(fork_profit=1.5)
if should_skip:
    print("Пропускаем вилку — низкая активность")

# Запись ставки
engine.record_bet()

# Статистика
stats = engine.get_stats()
# {
#   "current_state": "active",
#   "total_bets": 45,
#   "bets_today": 12,
#   "bets_last_hour": 3,
#   "limits": {
#     "hour_remaining": 17,
#     "day_remaining": 88
#   }
# }
```

**Интеграция со сканером**:

```python
from backend.antipattern import activity_scheduler

# Добавление аккаунтов
activity_scheduler.add_account("account_1")
activity_scheduler.add_account("account_2")

# В главном цикле:
async def main_loop():
    while True:
        for account_id in activity_scheduler.engines.keys():
            action = await activity_scheduler.get_next_action(account_id)
            
            if action["action"] == "bet":
                # Поиск и размещение вилки
                fork = await find_fork()
                if fork:
                    await place_bet(account_id, fork)
                    activity_scheduler.engines[account_id].record_bet()
            else:
                logger.debug(f"{account_id}: {action['reason']}")
        
        await asyncio.sleep(60)  # Проверка каждую минуту
```

---

### 4. Stats Dashboard ✅
**Файл**: `dashboard.py`

**Запуск**:
```bash
streamlit run dashboard.py
```

**Функции**:
- Общий банк и ROI
- Статистика по букмекерам
- Динамика прибыли (графики)
- Алерты и уведомления
- Рекомендации по ребалансировке

**Экспорт данных**:

```python
# Сохранение статистики для dashboard
def export_stats(filepath="data/stats.json"):
    stats = {
        "total_bankroll": bankroll_manager.total_bankroll,
        "total_profit": sum(b.profit for b in bankroll_manager.banks.values()),
        "overall_roi": bankroll_manager.get_stats()["overall_roi"],
        "total_bets": bankroll_manager.get_stats()["total_bets"],
        "win_rate": bankroll_manager.get_stats()["win_rate"],
        "bookmakers": {
            name: bank.to_dict() 
            for name, bank in bankroll_manager.banks.items()
        },
        "daily_profit": get_daily_profit(),  # Ваша функция
        "alerts": bankroll_manager.alerts[-10:],
        "rebalance_recommendations": bankroll_manager.get_rebalance_recommendations()
    }
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(stats, f, indent=2, ensure_ascii=False)
```

---

### 5. Cookie/Session Persistence
**Файл**: `backend/storage/session_manager.py` (новый)

```python
import aiofiles
import json
from datetime import datetime, timedelta

class SessionManager:
    """Менеджер сессий и cookies"""
    
    def __init__(self, sessions_dir="sessions"):
        self.sessions_dir = sessions_dir
        os.makedirs(sessions_dir, exist_ok=True)
    
    async def save_session(self, account_id: str, context):
        """Сохранение сессии браузера"""
        cookies = await context.cookies()
        storage_state = await context.storage_state()
        
        session_data = {
            "account_id": account_id,
            "cookies": cookies,
            "storage_state": storage_state,
            "saved_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(days=30)).isoformat()
        }
        
        filepath = os.path.join(self.sessions_dir, f"{account_id}.json")
        async with aiofiles.open(filepath, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(session_data, indent=2))
        
        logger.info(f"Сессия {account_id} сохранена")
    
    async def load_session(self, account_id: str) -> Optional[Dict]:
        """Загрузка сессии"""
        filepath = os.path.join(self.sessions_dir, f"{account_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        async with aiofiles.open(filepath, 'r', encoding='utf-8') as f:
            session_data = json.loads(await f.read())
        
        # Проверка срока действия
        expires = datetime.fromisoformat(session_data["expires_at"])
        if datetime.utcnow() > expires:
            logger.warning(f"Сессия {account_id} истекла")
            return None
        
        return session_data
    
    async def restore_session(self, account_id: str, context):
        """Восстановление сессии в браузере"""
        session_data = await self.load_session(account_id)
        
        if session_data:
            await context.add_cookies(session_data["cookies"])
            logger.info(f"Сессия {account_id} восстановлена")
            return True
        
        return False
```

**Использование**:

```python
from backend.storage import SessionManager

session_manager = SessionManager()

# После успешного логина:
async def login_and_save(account_id, credentials):
    await bot.login(**credentials)
    
    # Проверка успешного входа
    if await is_logged_in():
        await session_manager.save_session(account_id, bot.context)

# При следующем запуске:
async def quick_login(account_id):
    restored = await session_manager.restore_session(account_id, bot.context)
    
    if restored:
        # Проверка валидности сессии
        if await is_session_valid():
            logger.info(f"Быстрый вход для {account_id}")
            return True
    
    # Полный логин
    return await login_and_save(account_id, credentials)
```

---

### 6. Docker Containerization
**Файл**: `Dockerfile` (новый)

```dockerfile
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    ca-certificates \
    fonts-liberation \
    libappindicator3-1 \
    libasound2 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Установка Playwright браузеров
RUN pip install playwright
RUN playwright install chromium
RUN playwright install-deps chromium

# Рабочая директория
WORKDIR /app

# Копирование зависимостей
COPY requirements.txt .
RUN pip install -r requirements.txt

# Копирование кода
COPY . .

# Создание директорий
RUN mkdir -p logs data sessions profiles

# Переменные окружения
ENV PYTHONUNBUFFERED=1
ENV REDIS_HOST=redis
ENV REDIS_PORT=6379

# Запуск
CMD ["python", "main.py"]
```

**docker-compose.yml**:

```yaml
version: '3.8'

services:
  scanner:
    build: .
    container_name: vilki-scanner
    environment:
      - REDIS_HOST=redis
      - TELEGRAM_TOKEN=${TELEGRAM_TOKEN}
      - TELEGRAM_CHAT_ID=${TELEGRAM_CHAT_ID}
    volumes:
      - ./logs:/app/logs
      - ./data:/app/data
      - ./sessions:/app/sessions
      - ./profiles:/app/profiles
    depends_on:
      - redis
    restart: unless-stopped
  
  redis:
    image: redis:7-alpine
    container_name: vilki-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
  
  dashboard:
    image: vilki-scanner
    container_name: vilki-dashboard
    command: streamlit run dashboard.py --server.port=8501
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
    depends_on:
      - scanner
    restart: unless-stopped

volumes:
  redis_data:
```

**Запуск**:

```bash
# Сборка
docker-compose build

# Запуск
docker-compose up -d

# Логи
docker-compose logs -f scanner

# Остановка
docker-compose down
```

**Масштабирование**:

```bash
# Запуск 5 инстансов сканера
docker-compose up -d --scale scanner=5

# Мониторинг
docker stats
```

---

## 🎯 Полная интеграция

### main.py (обновленный)

```python
import asyncio
from backend.captcha import CaptchaSolver, CaptchaConfig
from backend.bankroll import SmartBankrollManager, KellyConfig
from backend.antipattern import AntiPatternEngine, ActivityConfig
from backend.notifications import NotificationManager, TelegramConfig
from backend.storage import SessionManager
from desktop.bot import BettingBot

async def main():
    # Инициализация модулей
    captcha_solver = CaptchaSolver(CaptchaConfig(
        service="2captcha",
        api_key="YOUR_KEY"
    ))
    
    bankroll = SmartBankrollManager(KellyConfig(
        kelly_fraction=0.25,
        min_stake=100,
        max_stake_percent=5.0
    ))
    
    # Добавление БК
    bankroll.add_bookmaker("marathon", 50000)
    bankroll.add_bookmaker("pinnacle", 50000)
    
    anti_pattern = AntiPatternEngine(ActivityConfig(
        active_hours=(8, 23),
        lunch_break=(13, 14)
    ))
    
    notifier = NotificationManager(TelegramConfig(
        token="YOUR_BOT_TOKEN",
        chat_id="YOUR_CHAT_ID"
    ))
    
    session_manager = SessionManager()
    
    bot = BettingBot(anti_detect=True, mouse_simulation=True)
    
    await captcha_solver.initialize()
    await notifier.initialize()
    await bot.initialize()
    
    # Главный цикл
    while True:
        try:
            # Проверка активности
            delay = await anti_pattern.get_next_bet_delay()
            
            if delay > 1800:  # > 30 минут перерыв
                logger.info(f"Перерыв на {delay/60:.1f} мин")
                await asyncio.sleep(delay)
                continue
            
            # Поиск вилки
            fork = await find_fork()
            
            if fork:
                # Проверка Anti-Pattern
                if anti_pattern.should_skip_bet(fork.total_profit):
                    logger.debug("Пропуск вилки (anti-pattern)")
                    continue
                
                # Расчет ставок по Келли
                stakes = bankroll.calculate_optimal_stakes([
                    {"bookmaker": leg.bookmaker, "odds": leg.odds}
                    for leg in fork.legs
                ])
                
                # Размещение ставок
                for leg in fork.legs:
                    stake = stakes.get(leg.bookmaker, 0)
                    
                    if stake > 0:
                        # Проверка капчи
                        if await has_captcha(bot.page):
                            solution = await captcha_solver.solve_from_page(bot.page)
                            await apply_captcha_solution(bot.page, solution)
                        
                        # Ставка
                        success = await bot.place_bet(leg, stake)
                        
                        if success:
                            bankroll.record_bet(
                                bookmaker=leg.bookmaker,
                                stake=stake,
                                odds=leg.odds,
                                won=False  # Будет обновлено
                            )
                            anti_pattern.record_bet()
                            
                            # Уведомление
                            await notifier.notify_bet({
                                "bookmaker": leg.bookmaker,
                                "selection": leg.selection,
                                "odds": leg.odds,
                                "stake": stake
                            })
                
                # Сохранение статистики для dashboard
                export_stats("data/stats.json")
            
            await asyncio.sleep(60)
            
        except KeyboardInterrupt:
            logger.info("Остановка по Ctrl+C")
            break
        except Exception as e:
            logger.error(f"Ошибка в цикле: {e}")
            await notifier.notify_error(str(e))
            await asyncio.sleep(300)
    
    # Закрытие
    await bot.close()
    await captcha_solver.close()
    await notifier.close()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## ✅ Чеклист готовности

- [ ] Настроен 2Captcha/Anti-Captcha
- [ ] Инициализирован Bankroll Manager с Келли
- [ ] Настроен Anti-Pattern Engine
- [ ] Запущен Dashboard (streamlit)
- [ ] Настроены Telegram уведомления
- [ ] Сохранение сессий работает
- [ ] Docker контейнеры запущены
- [ ] Тестовый прогон на 1 аккаунте
- [ ] Масштабирование на 5+ аккаунтов

---

**🎰 Твоя система теперь — автономный печатный станок! 🚀**
