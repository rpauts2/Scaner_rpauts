# 👑 ABSOLUTE GOD MODE — Финальная Конфигурация

> **Внимание**: Это документация для системы уровня $10,000+. Используй с умом.

---

## 🎯 Что такое God Mode?

Это режим, где система думает на **3 шага вперед букмекера**:

1. **Предвидит** движение линии (через биржи)
2. **Обходит** персональные лимиты (Shadow Check)
3. **Мимикрирует** под идеального игрока (Fake Activity)
4. **Защищается** на уровне ядра (Canvas + WebGL Spoofing)

---

## 🔥 Модуль 1: Personal Limit Scanner

### Проблема
БК режет лимиты аккаунтам-вилочникам. Попытка поставить выше лимита = сигнал антифроду.

### Решение: Shadow Check

```python
from backend.bankroll import limit_scanner, limit_adapter

# Проверка лимита ПЕРЕД ставкой
async def place_bet_with_limit_check(page, bookmaker, account_id, stake):
    # 1. Сканирование лимита
    available_limit = await limit_scanner.check_personal_limit(
        page, bookmaker, account_id, stake
    )
    
    # 2. Адаптация ставки
    adapted_stake = limit_adapter.adapt_stake(
        bookmaker, account_id, stake
    )
    
    # 3. Проверка: стоит ли ставить
    if limit_scanner.is_account_limited(bookmaker, account_id):
        # 4. Замена аккаунта если нужно
        new_account = await account_swap.swap_limited_account(
            bookmaker, account_id, adapted_stake
        )
        if new_account:
            account_id = new_account
    
    # 5. Размещение ставки
    await place_bet(page, account_id, adapted_stake)
```

### Как это работает:

1. **Ввод суммы** → БК показывает «Макс. ставка: 124.50₽»
2. **Считывание** → MutationObserver ловит текст за 200мс
3. **Коррекция** → Келли пересчитывается под 124₽
4. **Ставка** → Размещается адаптированная сумма

### UI Интеграция

В Dashboard добавь виджет:

```python
# В dashboard.py
st.subheader("🛡️ Здоровье аккаунтов")

stats = limit_scanner.get_stats()
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Всего аккаунтов", stats["total_accounts"])

with col2:
    st.metric("Ограничено", stats["limited_accounts"], delta="⚠️")

with col3:
    st.metric("Средний Trust Score", f"{stats['avg_trust_score']:.0f}%",
              delta="🟢" if stats["avg_trust_score"] > 80 else "🔴")
```

---

## 🔥 Модуль 2: Phantom Odds (Опережение линии)

### Концепция
Биржа (Betfair) движется на 0.5-1.5 сек раньше БК.

### Реализация

```python
# backend/engine/predictor.py
import asyncio
from typing import Optional, Dict, Any

class ValuePredictor:
    """Предсказатель движения линии"""
    
    def __init__(self, exchange_api_key: str):
        self.exchange_api = exchange_api_key  # Betfair API
    
    async def check_momentum(
        self,
        event_id: str,
        bk_odd: float,
        market: str = "OVER_UNDER"
    ) -> bool:
        """
        Проверка импульса
        
        Returns:
            True если кэф на бирже УЖЕ упал
        """
        # Получение кэфа с биржи
        exchange_odd = await self._get_exchange_odd(event_id, market)
        
        # Если на бирже кэф СИЛЬНО ниже — это сигнал
        if exchange_odd < (bk_odd * 0.95):
            logger.info(f"🚀 [PREDICTOR] Опережение! Биржа: {exchange_odd}, БК: {bk_odd}")
            return True
        
        return False
    
    async def _get_exchange_odd(self, event_id: str, market: str) -> Optional[float]:
        """Получение кэфа с Betfair"""
        # Реализация через Betfair API
        # Для примера:
        return 1.85  # Пример
    
    async def predict_and_strike(
        self,
        event_id: str,
        bk_odd: float,
        page: Page
    ):
        """Предсказание и мгновенная ставка"""
        if await self.check_momentum(event_id, bk_odd):
            # Мгновенная ставка до изменения линии
            await page.click(".odds-button")
            logger.info("✅ Успел до изменения!")
```

### Интеграция в сканер

```python
# В main_controller.py
from .engine import ValuePredictor

predictor = ValuePredictor(exchange_api_key="YOUR_BETFAIR_KEY")

# В execution_cycle:
opportunity = await self.select_best_opportunity(forks, middles)

if opportunity:
    # Проверка: не устарел ли кэф
    is_fresh = await predictor.check_momentum(
        opportunity["event_id"],
        opportunity["best_odd"]
    )
    
    if is_fresh:
        await self.place_opportunity(opportunity)
```

---

## 🔥 Модуль 3: Fake Activity Generator

### Концепция
Имитация «холостой» активности для отвода глаз.

### Реализация

```python
# backend/antifraud/fake_activity.py
import asyncio
import random
from playwright.async_api import Page

class FakeActivityGenerator:
    """Генератор ложной активности"""
    
    def __init__(self, page: Page):
        self.page = page
    
    async def start_idle_simulation(self):
        """Фоновая имитация активности"""
        while True:
            action = random.choice([
                self.hover_banners,
                self.select_text,
                self.scroll_random,
                self.visit_safe_pages
            ])
            
            await action()
            
            # Случайная пауза 10-30 сек
            await asyncio.sleep(random.uniform(10, 30))
    
    async def hover_banners(self):
        """Наведение на баннеры"""
        banners = await self.page.query_selector_all("[class*='banner'], [class*='promo']")
        for banner in banners[:3]:  # Первые 3
            await banner.hover()
            await asyncio.sleep(random.uniform(0.5, 2.0))
    
    async def select_text(self):
        """Выделение текста (якобы читаем)"""
        try:
            # Имитация выделения текста в правилах
            await self.page.mouse.move(100, 200)
            await self.page.mouse.down()
            await self.page.mouse.move(300, 250)
            await asyncio.sleep(0.5)
            await self.page.mouse.up()
        except:
            pass
    
    async def scroll_random(self):
        """Случайный скролл"""
        y = random.randint(100, 500)
        await self.page.mouse.wheel(0, y)
        await asyncio.sleep(random.uniform(1, 3))
    
    async def visit_safe_pages(self):
        """Посещение безопасных страниц"""
        pages = [
            "/about",
            "/contacts",
            "/rules",
            "/promotions"
        ]
        
        page_path = random.choice(pages)
        await self.page.goto(page_path, wait_until="networkidle")
        await asyncio.sleep(random.uniform(3, 8))
```

### Интеграция

```python
# В main_controller.py
from .antifraud import FakeActivityGenerator

async def start(self):
    # Запуск фонового генератора активности
    fake_activity = FakeActivityGenerator(self.page)
    asyncio.create_task(fake_activity.start_idle_simulation())
    
    # Основной цикл
    while self.is_running:
        await self.execution_cycle()
```

---

## 🔥 Модуль 4: Smart Rounding (Умное округление)

### Концепция
Ставки вида 14,234₽ — триггер для бана. Округляем до «человеческих» чисел.

### Реализация

```python
# backend/bankroll/rounder.py
import random

class SmartRounding:
    """Умное округление ставок"""
    
    @staticmethod
    def human_round(stake: float, context: Dict) -> int:
        """
        Округление с учетом контекста
        
        Args:
            stake: Рассчитанная сумма
            context: Контекст матча (средние ставки в линии)
        
        Returns:
            Округленная сумма
        """
        # Базовое округление до сотен
        rounded = round(stake / 100) * 100
        
        # Добавляем «человеческий» шум
        noise = random.choice([-50, 0, 50, -100, 100])
        rounded += noise
        
        # Проверка: не слишком ли выделяется
        avg_stake = context.get("avg_stake_in_match", 5000)
        
        if rounded > avg_stake * 3:
            # Слишком много — округляем вниз
            rounded = round(avg_stake * 2.5 / 100) * 100
        
        return int(rounded)
    
    @staticmethod
    def get_typical_stakes() -> list:
        """Типичные суммы ставок попанов"""
        return [
            100, 200, 300, 500,
            1000, 1500, 2000, 2500,
            5000, 7500, 10000
        ]
```

### Использование

```python
from backend.bankroll import SmartRounding

# Расчет
kelly_stake = 14234  # По Келли

# Округление
human_stake = SmartRounding.human_round(
    kelly_stake,
    context={"avg_stake_in_match": 5000}
)

print(f"Ставка: {human_stake}₽")  # 14200₽
```

---

## 🔥 Модуль 5: Canvas + WebGL Spoofing

### Концепция
Каждый контейнер Docker = уникальный fingerprint.

### Реализация

```python
# backend/antidetect/canvas_spoof.py
import random

class CanvasSpoof:
    """Подмена Canvas fingerprint"""
    
    @staticmethod
    def generate_noise() -> str:
        """Генерация уникального шума"""
        return f"{random.random():.16f}"
    
    @staticmethod
    def get_webgl_config() -> Dict:
        """Уникальная WebGL конфигурация"""
        configs = [
            {
                "vendor": "Intel Inc.",
                "renderer": "Intel Iris OpenGL Engine",
                "memory": 1536
            },
            {
                "vendor": "NVIDIA Corporation",
                "renderer": "NVIDIA GeForce GTX 1060",
                "memory": 6144
            },
            {
                "vendor": "ATI Technologies Inc.",
                "renderer": "AMD Radeon Pro 560",
                "memory": 4096
            }
        ]
        return random.choice(configs)
    
    @staticmethod
    def get_screen_resolution() -> tuple:
        """Уникальное разрешение с шумом"""
        base_resolutions = [
            (1920, 1080),
            (1366, 768),
            (2560, 1440),
            (1440, 900)
        ]
        
        base = random.choice(base_resolutions)
        
        # Добавляем шум ±10 пикселей
        width = base[0] + random.randint(-10, 10)
        height = base[1] + random.randint(-10, 10)
        
        return (width, height)
```

### Docker интеграция

```yaml
# docker-compose.yml
services:
  scanner-1:
    build: .
    environment:
      - CANVAS_SPOOF_ID=1
      - WEBGL_VENDOR=Intel
      - SCREEN_RES=1920x1080
  
  scanner-2:
    build: .
    environment:
      - CANVAS_SPOOF_ID=2
      - WEBGL_VENDOR=NVIDIA
      - SCREEN_RES=1366x768
```

---

## 🛡️ Финальная защита: Greedy Limit Stop

### Концепция
Если аккаунт выиграл +50% за день — СТОП. Обычные люди так не выигрывают.

### Реализация

```python
# backend/bankroll/greedy_limit.py
from datetime import datetime, timedelta

class GreedyLimitStop:
    """Стоп-лосс для «жадных»"""
    
    def __init__(self, max_daily_profit_percent: float = 50.0):
        self.max_daily_profit = max_daily_profit_percent
        self.daily_stats = {}  # account_id -> {profit, start_date}
    
    def should_stop(self, account_id: str, current_balance: float, initial_balance: float) -> bool:
        """Проверка: пора ли останавливать"""
        today = datetime.utcnow().date()
        
        if account_id not in self.daily_stats:
            self.daily_stats[account_id] = {
                "start_balance": initial_balance,
                "date": today
            }
        
        stats = self.daily_stats[account_id]
        
        # Новый день — сброс
        if stats["date"] != today:
            stats["start_balance"] = current_balance
            stats["date"] = today
            return False
        
        # Расчет профита за день
        daily_profit = ((current_balance - stats["start_balance"]) / stats["start_balance"]) * 100
        
        if daily_profit >= self.max_daily_profit:
            logger.warning(f"🛑 GREEDY LIMIT: {account_id} выиграл {daily_profit:.1f}% за день")
            return True
        
        return False
```

---

## 📊 UI: The Dark HUD 2.0

### Обновленный интерфейс

```jsx
// В dashboard.py или React компоненте
st.subheader("🛡️ Anti-Fraud Health")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Stealth Mode", "EXCELLENT", delta="🟢")

with col2:
    trust = limit_scanner.get_stats()["avg_trust_score"]
    st.metric("Trust Score", f"{trust:.0f}%", 
              delta="🟢" if trust > 80 else "🔴")

with col3:
    st.metric("Fingerprint", "UNIQUE_ID_8291", delta="✅")

with col4:
    st.metric("Last Human Action", "Scroll: 3s ago", delta="👤")

# Виджет лимитов
st.subheader("📏 Персональные лимиты")

for bk, limit in limit_scanner.limits.items():
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write(f"**{bk}**")
    
    with col2:
        st.progress(limit.trust_score / 100)
    
    with col3:
        if limit.is_limited:
            st.error(f"Лимит: {limit.max_stake}₽")
        else:
            st.success(f"Лимит: {limit.max_stake}₽")
```

---

## ✅ Финальный чеклист God Mode

- [ ] **Limit Scanner** — проверка лимитов перед ставкой
- [ ] **Phantom Odds** — опережение через биржу
- [ ] **Fake Activity** — фоновая имитация
- [ ] **Smart Rounding** — человеческие суммы
- [ ] **Canvas Spoof** — уникальные fingerprints
- [ ] **Greedy Stop** — стоп-лосс +50%/день
- [ ] **Account Swap** — авто-замена ограниченных аккаунтов

---

## 🚀 Запуск God Mode

```bash
# 1. Настройка .env
BETFAIR_API_KEY=your_key
CANVAS_SPOOF_ENABLED=true
GREEDY_LIMIT_PERCENT=50

# 2. Конфигурация
[limit_scanner]
enabled = true
auto_swap = true

[phantom_odds]
enabled = true
exchange = betfair

[fake_activity]
enabled = true
idle_simulation = true

# 3. Запуск
python backend/main_controller.py --god-mode
```

---

**👑 GHOST IMPERIUM: ABSOLUTE GOD MODE — АКТИВИРОВАН**

*Теперь ты не просто играешь. Ты доминируешь.*

*Удачи, Призрак! 👻💰*
