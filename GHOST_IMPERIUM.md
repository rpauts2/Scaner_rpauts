# 👻 GHOST IMPERIUM — Невидимый Арбитраж
## Стратегия максимального скрытия и математического превосходства

---

## 🎯 Философия Ghost Imperium

> **«Лучшая вилка — та, которую БК не заметила»**

Мы не побеждаем букмекеров в лоб. Мы **невидимы** для их систем детекции.

### Три кита Ghost Imperium:

1. **Математика** — только 100% арбитраж (вилки + коридоры)
2. **Маскировка** — имитация обычного игрока (dummy bets)
3. **Скрытность** — kernel-level клики, рандомизация паттернов

---

## 🧩 Архитектура

```
┌──────────────────────────────────────────────────────────────┐
│                    GHOST IMPERIUM                            │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐ │
│  │   Scanner      │  │   Middles      │  │   Dummy        │ │
│  │   Deep JSON    │  │   Finder       │  │   Bets         │ │
│  │   • Pinnacle   │  │   • Totals     │  │   • Fake       │ │
│  │   • Marathon   │  │   • Handicaps  │  │   • Popan      │ │
│  │   • Fonbet     │  │   • Asian      │  │   • Casino     │ │
│  └────────────────┘  └────────────────┘  └────────────────┘ │
│                                                              │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐ │
│  │   Anti-Detect  │  │   Kernel       │  │   Bankroll     │ │
│  │   Fingerprint  │  │   Clicker      │  │   Manager      │ │
│  │   • Stealth    │  │   • WinAPI     │  │   • Kelly      │ │
│  │   • Proxy      │  │   • Beziers    │  │   • Rebalance  │ │
│  │   • Sessions   │  │   • Delays     │  │   • Stats      │ │
│  └────────────────┘  └────────────────┘  └────────────────┘ │
│                                                              │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐ │
│  │   Telegram     │  │   Dashboard    │  │   Docker       │ │
│  │   Bot          │  │   HUD          │  │   Scale        │ │
│  │   • Alerts     │  │   • Stats      │  │   • 50+        │ │
│  │   • Commands   │  │   • Live       │  │   • Isolated   │ │
│  │   • Panic      │  │   • ROI        │  │   • Auto       │ │
│  └────────────────┘  └────────────────┘  └────────────────┘ │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔥 Модуль 1: Middles Finder (Коридоры)

### Что такое коридоры?

**Коридор** — это ситуация, где при определенном исходе выигрывают **обе ставки**.

**Пример:**
- БК А: ТБ 2.5 @ 2.10
- БК Б: ТМ 3.5 @ 2.05

**Результаты:**
| Голы | ТБ 2.5 | ТМ 3.5 | Итог |
|------|--------|--------|------|
| 0-2  | ❌ | ✅ | -100% + 205% = **+105%** |
| 3    | ✅ | ✅ | **+110%** (коридор!) |
| 4+   | ✅ | ❌ | 210% - 100% = **+110%** |

**Преимущества коридоров:**
- Выглядят как обычные ставки на тоталы
- Двойной выигрыш при попадании
- Меньше внимания от антифрода

### Использование

```python
from backend.engine import MiddlesFinder

finder = MiddlesFinder()

# Поиск коридоров на тоталах
middles = finder.find_middles_totals(events_a, events_b)

# Фильтрация прибыльных
profitable = finder.filter_profitable_middles(middles, min_confidence=0.7)

# Для каждого коридора
for middle in profitable:
    print(f"Коридор: {middle.gap_start} - {middle.gap_end}")
    print(f"Двойной выигрыш: {middle.scenario_double_win}₽")
    print(f"Вероятность: {middle.prob_double_win:.1%}")
    
    # Расчет ставок
    stake_a, stake_b = finder.calculate_optimal_stakes(middle, total_bank=1000)
    print(f"Ставки: {stake_a}₽ + {stake_b}₽")
```

### Интеграция со сканером

```python
# В главном цикле
from backend.engine import ForkCalculator, MiddlesFinder

fork_calc = ForkCalculator()
middles_finder = MiddlesFinder()

# Поиск вилок
forks = fork_calc.find_forks_1x2(events_dict)

# Поиск коридоров
middles = middles_finder.find_middles_totals(events_a, events_b)

# Приоритет: коридоры > вилки
if middles:
    # Коридор найден — ставим
    await place_middle(middles[0])
elif forks:
    # Вилка найдена — ставим
    await place_fork(forks[0])
```

---

## 🔥 Модуль 2: Dummy Bets (Имитация попана)

### Зачем нужны «глупые» ставки?

Антифрод БК ищет паттерны:
- ✅ Ставки только на вилки
- ✅ Никаких проигрышей
- ✅ Ставки на редкие рынки

**Решение:** Имитация обычного игрока:
- ✅ Ставки на фаворитов с низким кэфом
- ✅ Маленькие экспрессы
- ✅ Live-ставки на эмоциях
- ✅ Иногда проигрыши
- ✅ Иногда казино

### Конфигурация

```python
from backend.antipattern import DummyBetsGenerator, DummyBetConfig

config = DummyBetConfig(
    dummy_bets_per_day=1,        # 1 «глупая» ставка в день
    max_dummy_stake=500,         # Макс. 500₽
    bet_types=[
        "single_favorite",   # Ставка на фаворита
        "express_small",     # Маленький экспресс
        "live_random",       # Случайная live
        "casino_spin"        # Казино
    ],
    type_probabilities={
        "single_favorite": 0.4,
        "express_small": 0.3,
        "live_random": 0.2,
        "casino_spin": 0.1
    }
)

generator = DummyBetsGenerator(config)
```

### Генерация «глупой» ставки

```python
# Проверка необходимости
if generator.should_make_dummy_bet(account_id):
    # Генерация
    bet = await generator.generate_dummy_bet(
        account_id,
        available_events=events
    )
    
    if bet:
        print(f"Dummy-ставка: {bet['type']}")
        print(f"Сумма: {bet['stake']}₽")
        print(f"Причина: {bet['reason']}")
        
        # Размещение
        await place_bet(bet)
        
        # Запись результата
        generator.record_dummy_bet(account_id, bet, result="lost")  # Специально проиграли
```

### Типы «глупых» ставок

#### 1. Single Favorite
```python
# Ставка на явного фаворита (кэф < 1.5)
{
    "type": "single_favorite",
    "event": "Man City vs Sheffield",
    "selection": "1",  # Победа Man City
    "odds": 1.25,
    "stake": 300
}
```

#### 2. Express Small
```python
# Маленький экспресс из 2-3 событий
{
    "type": "express_small",
    "legs": [
        {"event": "Real Madrid - Sevilla", "selection": "1", "odds": 1.45},
        {"event": "Bayern - Dortmund", "selection": "ТБ 2.5", "odds": 1.55}
    ],
    "total_odds": 2.25,
    "stake": 200
}
```

#### 3. Live Random
```python
# Случайная live-ставка (имитация азарта)
{
    "type": "live_random",
    "event": "Lakers vs Bulls (LIVE)",
    "selection": "ТБ 195.5",
    "odds": 1.90,
    "stake": 150
}
```

#### 4. Casino Spin
```python
# Прокрутка в казино (полная маскировка)
{
    "type": "casino_spin",
    "game": "slots",
    "stake": 100
}
```

---

## 🔥 Модуль 3: Kernel-Level Clicker (Rust)

### Зачем нужны системные клики?

Playwright клики детектируются:
```javascript
// Антифрод видит:
if (event.synthetic) {
    flag_as_bot();
}
```

**Решение:** Клики через WinAPI на уровне ядра:

### Rust реализация

```rust
// src-tauri/src/kernel_input.rs
use winapi::um::winuser::{mouse_event, MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP, MOUSEEVENTF_MOVE};
use std::thread;
use std::time::Duration;

/// «Человеческий» клик через WinAPI
pub fn human_click(x: i32, y: i32, duration_ms: u64) {
    unsafe {
        // 1. Движение к точке (кривая Безье)
        move_mouse_bezier(x, y, duration_ms);
        
        // 2. Пауза «прицеливания»
        thread::sleep(Duration::from_millis(120));
        
        // 3. Нажатие
        mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0);
        
        // 4. Удержание
        thread::sleep(Duration::from_millis(50));
        
        // 5. Отпускание
        mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0);
    }
}

/// Движение по кривой Безье
fn move_mouse_bezier(target_x: i32, target_y: i32, duration_ms: u64) {
    let steps = 60;
    let start_x = 0;
    let start_y = 0;
    
    // Контрольная точка (случайное отклонение)
    let control_x = start_x + (target_x - start_x) / 2 + random_offset(100);
    let control_y = start_y + (target_y - start_y) / 2 + random_offset(100);
    
    for i in 0..steps {
        let t = i as f64 / steps as f64;
        
        // Кривая Безье 2-го порядка
        let x = ((1.0 - t).powi(2) * start_x as f64 
               + 2.0 * (1.0 - t) * t * control_x as f64 
               + t.powi(2) * target_x as f64) as i32;
        
        let y = ((1.0 - t).powi(2) * start_y as f64 
               + 2.0 * (1.0 - t) * t * control_y as f64 
               + t.powi(2) * target_y as f64) as i32;
        
        mouse_event(MOUSEEVENTF_MOVE, x, y, 0, 0);
        thread::sleep(Duration::from_millis(duration_ms / steps));
    }
}

fn random_offset(max: i32) -> i32 {
    rand::random::<i32>() % max - max / 2
}
```

### Интеграция с Python

```python
# Вызов Rust функции из Python
import ctypes

# Загрузка DLL
rust_lib = ctypes.CDLL("./target/release/kernel_input.dll")

# Обертка
def kernel_click(x, y):
    rust_lib.human_click(ctypes.c_int(x), ctypes.c_int(y), ctypes.c_int(1000))

# Использование
kernel_click(500, 300)  # Клик по координатам
```

---

## 🔥 Модуль 4: Telegram Commands

### Команды управления

```python
from backend.notifications import TelegramNotifier

notifier = NotificationManager(telegram_config)

# /start — Запуск системы
async def cmd_start():
    await notifier.send_message("🚀 Запуск Ghost Imperium...")
    await start_scanner()

# /status — Текущий статус
async def cmd_status():
    stats = get_system_stats()
    
    message = f"""
👻 **GHOST IMPERIUM STATUS**

📊 Аккаунтов: {stats['accounts']}
💰 Банк: {stats['bankroll']}₽
📈 ROI: {stats['roi']:.2f}%
🎯 Вилок сегодня: {stats['forks_today']}
🀄 Коридоров: {stats['middles_today']}
🎭 Dummy-ставок: {stats['dummy_bets']}

⚡ Статус: {'🟢 ONLINE' if stats['running'] else '🔴 OFFLINE'}
    """
    
    await notifier.send_message(message)

# /panic — Экстренная остановка
async def cmd_panic():
    """Мгновенное закрытие всех сессий"""
    await stop_all_bots()
    await clear_all_cookies()
    await kill_all_browsers()
    
    await notifier.send_message("🚨 PANIC MODE: Все сессии закрыты")

# /withdraw — Рекомендации по выводу
async def cmd_withdraw():
    from backend.bankroll import bankroll_manager
    
    recommendations = bankroll_manager.get_rebalance_recommendations()
    
    message = "💰 **Рекомендации по выводу:**\n\n"
    for rec in recommendations:
        if rec['type'] == 'withdraw':
            message += f"📤 Вывести {rec['amount']}₽ из {rec['bookmaker']}\n"
    
    await notifier.send_message(message)

# /accounts — Список аккаунтов
async def cmd_accounts():
    from backend.antipattern import activity_scheduler
    
    status = activity_scheduler.get_all_accounts_status()
    
    message = "👥 **Аккаунты:**\n\n"
    for account_id, info in status.items():
        emoji = "🟢" if info['state'] == 'active' else "🟡"
        message += f"{emoji} {account_id}: {info['state']}\n"
    
    await notifier.send_message(message)
```

---

## 🎮 UI: Ghost HUD (Tauri + React)

### Концепт интерфейса

```jsx
// App.jsx (Tauri + React)
import { useState, useEffect } from 'react'

function GhostHUD() {
  const [stats, setStats] = useState({
    profit: 0,
    activeAccounts: 0,
    forksToday: 0,
    middlesToday: 0
  })
  
  const [mode, setMode] = useState('STEALTH') // STEALTH, AGGRESSIVE, HYBRID
  
  return (
    <div className="bg-black/90 border-l-4 border-green-500 p-4 w-80 font-mono text-xs text-green-400">
      {/* Header */}
      <div className="flex justify-between mb-4">
        <span className="font-bold">👻 GHOST IMPERIUM</span>
        <span className="animate-pulse">●</span>
      </div>
      
      {/* Stats */}
      <div className="space-y-2 mb-4">
        <div className="flex justify-between">
          <span>PROFIT:</span>
          <span className="text-white">+{stats.profit} USDT</span>
        </div>
        <div className="flex justify-between">
          <span>ACCOUNTS:</span>
          <span>{stats.activeAccounts}</span>
        </div>
        <div className="flex justify-between">
          <span>FORKS:</span>
          <span>{stats.forksToday}</span>
        </div>
        <div className="flex justify-between">
          <span>MIDDLES:</span>
          <span>{stats.middlesToday}</span>
        </div>
      </div>
      
      {/* Mode Selector */}
      <div className="border-t border-green-900 pt-2 mb-2">
        <div className="flex gap-2">
          <button 
            onClick={() => setMode('STEALTH')}
            className={`px-2 py-1 ${mode === 'STEALTH' ? 'bg-green-600' : 'bg-gray-800'}`}
          >
            STEALTH
          </button>
          <button 
            onClick={() => setMode('AGGRESSIVE')}
            className={`px-2 py-1 ${mode === 'AGGRESSIVE' ? 'bg-red-600' : 'bg-gray-800'}`}
          >
            AGGRESSIVE
          </button>
          <button 
            onClick={() => setMode('HYBRID')}
            className={`px-2 py-1 ${mode === 'HYBRID' ? 'bg-yellow-600' : 'bg-gray-800'}`}
          >
            HYBRID
          </button>
        </div>
      </div>
      
      {/* Live Log */}
      <div className="text-[10px] text-green-700 border-t border-green-900 pt-2">
        <p>LAST: MARATHON/PINNACLE (2.4%)</p>
        <p>MIDDLE: TBL 2.5-3.5 (HIT!)</p>
      </div>
    </div>
  )
}

export default GhostHUD
```

---

## 📊 Стратегии работы

### Режим 1: Stealth (Невидимый)

**Цель:** Максимальная скрытность, аккаунты живут месяцами

**Параметры:**
```python
KellyConfig(
    kelly_fraction=0.15,      # Очень консервативно
    max_stake_percent=3.0,    # Макс. 3% от банка
    dummy_bets_per_day=2,     # 2 «глупые» ставки в день
    max_bets_per_hour=10      # Макс. 10 ставок в час
)
```

**Тактика:**
- Только коридоры с вероятностью >30%
- Вилки >2% с разными БК
- Обязательные dummy-ставки
- Казино раз в 3 дня

### Режим 2: Aggressive (Блиц)

**Цель:** Выжать максимум за 1-3 дня

**Параметры:**
```python
KellyConfig(
    kelly_fraction=0.5,       # Полная сила Келли
    max_stake_percent=10.0,   # Макс. 10% от банка
    dummy_bets_per_day=0,     # Без «глупых» ставок
    max_bets_per_hour=30      # Макс. 30 ставок в час
)
```

**Тактика:**
- Все вилки >1%
- Аккаунты живут 1-3 дня
- Быстрый вывод прибыли

### Режим 3: Hybrid (Золотая середина)

**Цель:** Баланс между профитом и скрытностью

**Параметры:**
```python
KellyConfig(
    kelly_fraction=0.25,      # Quarter-Kelly
    max_stake_percent=5.0,    # Макс. 5% от банка
    dummy_bets_per_day=1,     # 1 «глупая» ставка
    max_bets_per_hour=15      # Макс. 15 ставок в час
)
```

**Тактика:**
- Коридоры + вилки
- Приоритет коридорам
- Аккаунты живут 2-4 недели

---

## 🚀 Быстрый старт Ghost Imperium

### 1. Установка

```bash
# Зависимости
pip install -r requirements.txt
playwright install chromium

# Rust (для kernel clicker)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
cargo install tauri-cli
```

### 2. Конфигурация

```bash
# .env файл
TELEGRAM_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
TWOCAPTCHA_KEY=your_2captcha_key

# config.ini
[ghost]
mode = stealth  # stealth, aggressive, hybrid
dummy_bets = true
kernel_clicks = true
```

### 3. Запуск

```bash
# Backend
python backend/main.py

# Dashboard
streamlit run dashboard.py

# Tauri UI (в новом терминале)
cd desktop
npm run tauri dev
```

### 4. Docker (продакшен)

```bash
# Сборка
docker-compose build

# Запуск 10 инстансов
docker-compose up -d --scale scanner=10

# Мониторинг
docker-compose logs -f
```

---

## ✅ Чеклист Ghost Imperium

- [ ] Middles Finder интегрирован
- [ ] Dummy Bets генератор настроен
- [ ] Kernel Clicker скомпилирован
- [ ] Telegram бот подключен
- [ ] Dashboard запущен
- [ ] Режим работы выбран (Stealth/Aggressive/Hybrid)
- [ ] Аккаунты прогреты (3 дня dummy-ставок)
- [ ] Прокси настроены (Geo-Match)
- [ ] Банк распределен (Kelly Config)

---

**👻 Ghost Imperium активирован. Невидимость включена. Прибыль пошла.**

*Удачи в тени, бро! 🌑💰*
