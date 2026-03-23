# 🛡️ ANTI-BAN PROTECTION — Комплексная защита от бана

> **Как выглядеть как реальный "лудик" и не попасться**

---

## 🎯 Что это?

Это **комплексная система защиты** которая имитирует поведение реального азартного игрока ("лудика"):

1. **Уникальный профиль** для каждого аккаунта
2. **Часы активности** как у обычного человека
3. **Эмоции и настроение** (тильт, азарт, осторожность)
4. **Человеческие ошибки** (опечатки, неправильные клики)
5. **Поведение на сайте** (просмотр статистики, казино, трансляций)

---

## 🔍 АНАЛИЗ ВСЕХ РИСКОВ:

### ❌ РИСК 1: Паттерны ставок

**Проблема:**
- Ставки только на вилки/коридоры
- Одинаковые суммы (10,000₽ вместо 9,847₽)
- 100% win rate
- Всегда максимальные лимиты

**Решение в системе:**
```python
# 1. Рандомизация сумм
stake = random.randint(8500, 11500)  # Вместо 10,000

# 2. Иногда проигрывать намеренно
if random.random() < 0.1:  # 10% шанс
    make_suboptimal_bet()

# 3. Миксовать с обычными ставками
if random.random() < 0.3:  # 30% ставок
    make_regular_bet()  # Не вилка
```

---

### ❌ РИСК 2: Временные паттерны

**Проблема:**
- Ставки в одно время
- Нет пауз между ставками
- Активность 24/7

**Решение:**
```python
# 1. "Часы работы"
active_hours = {
    "weekday": (18, 23),  # Пн-Пт: вечер
    "weekend": (12, 23)   # Сб-Вс: весь день
}

# 2. Обязательные перерывы
min_break_between_bets = random.randint(30, 120)  # 30 мин - 2 часа

# 3. "Сон" и "обед"
must_sleep_hours = (2, 8)  # Ночью не ставит
lunch_break = (13, 14)     # Обед 10% шанс
```

---

### ❌ РИСК 3: Финансовые паттерны

**Проблема:**
- Моментальный вывод после отыгрыша
- Всегда максимальные ставки
- Нет "эмоциональных" ставок

**Решение:**
```python
# 1. Задержка перед выводом
after_wagering_wait = random.randint(1, 5)  # 1-5 дней ждем

# 2. Не всегда макс. ставка
stake_percent = random.uniform(0.02, 0.10)  # 2-10% от банка

# 3. "Тильтование" после проигрыша
if lost_last_bet:
    next_stake *= random.uniform(1.2, 1.5)  # "Отыграться"
```

---

### ❌ РИСК 4: Поведенческие паттерны

**Проблема:**
- Прямой путь: депозит → ставка → вывод
- Нет навигации по сайту

**Решение:**
```python
# 1. "Прогулка" по сайту
pages_to_visit = ["/results", "/statistics", "/promotions", "/news"]
for page in random.sample(pages_to_visit, 2):
    await visit_page(page)
    await asyncio.sleep(random.uniform(30, 120))

# 2. Иногда казино
if random.random() < 0.15:  # 15% сессий
    await play_casino(minimal_stake=100)

# 3. Просмотр трансляций
if random.random() < 0.2:
    await watch_stream(minutes=random.randint(5, 30))
```

---

### ❌ РИСК 5: Технические паттерны

**Проблема:**
- Одинаковый fingerprint
- Те же тайминги запросов
- Нет "человеческих" ошибок

**Решение:**
```python
# 1. Ротация fingerprint
rotate_fingerprint_every = random.randint(1, 7)  # дней

# 2. Случайные задержки
request_delay = random.uniform(2, 8)  # секунд

# 3. Иногда "ошибаться"
if random.random() < 0.05:  # 5% шанс
    make_human_mistake()  # Опечатка, не тот кэф
```

---

## 🛡️ КАК РАБОТАЕТ СИСТЕМА:

### 1. Генерация профиля "лудика"

```python
from backend.antifraud import anti_ban_protection

# Регистрация аккаунта
anti_ban_protection.register_account(
    account_id="acc_123",
    bookmaker="marathon",
    created_at=datetime.utcnow()
)

# Система создает уникальный профиль:
{
    "age_range": "26-35",
    "experience_level": "regular",
    "preferred_sports": ["football", "tennis"],
    "preferred_markets": ["1X2", "Total"],
    "avg_stake_percent": 0.04,  # 4% от банка
    "active_hours": {"weekday": (18, 23)},
    "tilt_probability": 0.25,  # 25% шанс тильта
    "quirks": ["loves_expresses", "bets_on_home_teams"]
}
```

---

### 2. Проверка: ставить или нет

```python
# Перед каждой ставкой
should_bet, reason = await anti_ban_protection.should_place_bet(
    account_id="acc_123",
    bet_context={"is_fork": True, "profit": 2.5}
)

if not should_bet:
    print(f"❌ Не ставим: {reason}")
else:
    print(f"✅ Ставим: {reason}")
```

**Примеры вывода:**
```
❌ Не ставим: Неактивное время (сейчас 14:00, активен с 18:00)
❌ Не ставим: Слишком много вилок сегодня (3 уже было)
❌ Не ставим: Только что депозит — надо подождать
✅ Ставим: Можно ставить
```

---

### 3. Расчет "человеческой" суммы ставки

```python
stake = anti_ban_protection.calculate_human_stake(
    account_id="acc_123",
    bankroll=50000,
    is_confident=True  # Уверен в ставке
)

print(f"Ставка: {stake}₽")
# Вместо: 10000₽
# Может быть: 9850₽, 10200₽, 8900₽
```

**Факторы влияющие на сумму:**
- Настроение (азарт → больше, осторожность → меньше)
- Результат сессии (выигрыш → может увеличить, проигрыш → может отыграться)
- Уверенность в ставке
- Случайная вариация ±20%

---

### 4. Симуляция человеческого поведения

```python
# Во время сессии
await anti_ban_protection.simulate_human_behavior(
    account_id="acc_123",
    page=page  # Playwright page
)
```

**Что делает:**
- Случайные движения мыши (кривые, не прямые линии)
- Скроллинг страниц
- Посещение разделов: Результаты, Статистика, Новости
- Иногда заходит в казино (15% шанс)
- Иногда смотрит трансляции (20% шанс)
- Иногда делает ошибки (5% шанс)

---

### 5. Запись ставок в историю

```python
anti_ban_protection.record_bet(
    account_id="acc_123",
    stake=9850,
    odds=2.15,
    won=True,
    profit=11337,
    bet_type="fork"
)

# Система обновляет:
# - Статистику сессии
# - Общую историю
# - Настроение "лудика"
# - Риск бана
```

---

### 6. Решение о выводе

```python
should_withdraw, reason = anti_ban_protection.should_withdraw("acc_123")

if should_withdraw:
    print(f"💸 {reason}")
else:
    print(f"⏳ {reason}")
```

**Примеры:**
```
⏳ Слишком рано после отыгрыша (прошло 1 день, нужно 2+)
⏳ Слишком большой процент вывода (85% профита)
💸 ВЫВОДИ! Высокий риск бана!
```

---

### 7. Отчет по риску бана

```python
report = anti_ban_protection.get_ban_risk_report("acc_123")

print(f"""
🛡️ ОТЧЕТ ПО РИСКУ БАНА

Риск: {report['risk_level']}
Win Rate: {report['win_rate']:.1%}
Всего ставок: {report['total_bets']}
Прибыль: {report['net_profit']}₽
Предупреждения: {report['warnings']}
Лимиты порезаны: {report['limits_reduced']}

РЕКОМЕНДАЦИИ:
""")

for rec in report['recommendations']:
    print(f"• {rec}")
```

**Пример вывода:**
```
🛡️ ОТЧЕТ ПО РИСКУ БАНА

Риск: medium
Win Rate: 58.3%
Всего ставок: 15
Прибыль: 25000₽
Предупреждения: 0
Лимиты порезаны: False

РЕКОМЕНДАЦИИ:
• ⚠️ Сделай несколько проигрышных ставок
• 📊 Нужно больше ставок для статистики
```

---

## 📊 УРОВНИ РИСКА БАНА:

| Уровень | Win Rate | Ставок | Прибыль | Действия |
|---------|----------|--------|---------|----------|
| **LOW** (0-20%) | <50% | >50 | <100% | Работаем как обычно |
| **MEDIUM** (20-50%) | 50-60% | 20-50 | 100-200% | Снижаем активность |
| **HIGH** (50-80%) | 60-70% | 10-20 | 200-300% | Пауза 3-5 дней |
| **CRITICAL** (80-100%) | >70% | <10 | >300% | СРОЧНЫЙ ВЫВОД! |

---

## 🎯 НАСТРОЙКИ "ЛУДИКА":

### Профиль новичка (Newbie)

```python
{
    "experience_level": "newbie",
    "avg_stake_percent": 0.05,  # 5% от банка
    "max_stake_percent": 0.15,
    "bets_per_session": 2-4,
    "tilt_probability": 0.3,  # Часто тильтует
    "chase_losses": True,  # Отыгрывается
    "increase_after_win": True  # Повышает после выигрыша
}
```

**Поведение:**
- Ставит больше % от банка
- Часто тильтует после проигрыша
- Повышает ставки после выигрыша
- Меньше думает перед ставкой

---

### Профиль опытного (Experienced)

```python
{
    "experience_level": "experienced",
    "avg_stake_percent": 0.02,  # 2% от банка
    "max_stake_percent": 0.08,
    "bets_per_session": 3-6,
    "tilt_probability": 0.15,  # Редко тильтует
    "chase_losses": False,  # Не отыгрывается
    "increase_after_win": False  # Не повышает
}
```

**Поведение:**
- Ставит меньше % от банка
- Редко эмоционален
- Более осторожный
- Чаще делает "прогулки" по сайту

---

## ⚠️ КРИТИЧЕСКИЕ ПРАВИЛА:

### 1. Правило "3 вилок в день"

```python
# Не больше 3 вилок в день на аккаунт
if forks_today >= 3:
    if random.random() < 0.5:  # 50% шанс пропустить
        return False, "Слишком много вилок"
```

### 2. Правило "30 минут после депозита"

```python
# Не ставить сразу после депозита
if just_deposited(minutes=30):
    if random.random() < 0.7:  # 70% шанс подождать
        return False, "Только что депозит"
```

### 3. Правило "2 дня после отыгрыша"

```python
# Не выводить сразу после отыгрыша
if days_since_wagering < 2:
    return False, "Слишком рано после отыгрыша"
```

### 4. Правило "80% профита"

```python
# Не выводить больше 80% профита
if withdraw_percent > 0.8:
    return False, "Слишком большой процент вывода"
```

### 5. Правило "5% ошибок"

```python
# Иногда делать человеческие ошибки
if random.random() < 0.05:
    make_human_mistake()  # Опечатка, не тот кэф
```

---

## 🎮 ИНТЕГРАЦИЯ В СИСТЕМУ:

```python
# В main_controller.py

from backend.antifraud import anti_ban_protection

class GhostImperiumController:
    async def place_bet_with_protection(self, account_id: str, bet_data: Dict):
        # 1. Проверка: ставить или нет
        should_bet, reason = await anti_ban_protection.should_place_bet(
            account_id,
            bet_context=bet_data
        )
        
        if not should_bet:
            logger.info(f"⏸️ Пропуск ставки: {reason}")
            return False
        
        # 2. Расчет "человеческой" суммы
        human_stake = anti_ban_protection.calculate_human_stake(
            account_id,
            bankroll=bet_data['bankroll'],
            is_confident=bet_data.get('confident', False)
        )
        
        # 3. Симуляция поведения
        await anti_ban_protection.simulate_human_behavior(
            account_id,
            page=self.page
        )
        
        # 4. Размещение ставки
        success = await self._place_bet(account_id, human_stake, bet_data)
        
        # 5. Запись в историю
        if success:
            anti_ban_protection.record_bet(
                account_id,
                stake=human_stake,
                odds=bet_data['odds'],
                won=False,  # Будет обновлено позже
                profit=0,
                bet_type="fork"
            )
        
        return success
```

---

## ✅ ЧЕКЛИСТ ЗАЩИТЫ:

- [x] **Уникальный профиль** для каждого аккаунта
- [x] **Часы активности** (не 24/7)
- [x] **Паузы между ставками** (30 мин - 2 часа)
- [x] **Рандомизация сумм** (не одинаковые)
- [x] **Человеческие ошибки** (5% шанс)
- [x] **Прогулки по сайту** (результаты, статистика)
- [x] **Иногда казино** (15% сессий)
- [x] **Просмотр трансляций** (20% сессий)
- [x] **Эмоции и настроение** (тильт, азарт)
- [x] **Отыгрывание после проигрыша** (60% аккаунтов)
- [x] **Задержка перед выводом** (2+ дня)
- [x] **Лимит на вилки** (3 в день)
- [x] **Пауза после депозита** (30 мин)
- [x] **Ротация fingerprint** (раз в 1-7 дней)

---

**🛡️ ANTI-BAN PROTECTION: КОМПЛЕКСНАЯ ЗАЩИТА**

*Теперь каждый аккаунт выглядит как уникальный "лудик" со своими привычками, эмоциями и ошибками!*

*Букмекеры будут думать что это реальные люди, а не боты!* 🎭💰
