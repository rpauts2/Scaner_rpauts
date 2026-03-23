# 🎁 BONUS HUNT 4.0 — Wagering Conditions Engine

> **Учет ВСЕХ условий отыгрыша: ординары, экспрессы 2+, экспрессы 3+, мин. кэфы и т.д.**

---

## 🎯 Что такое Bonus Hunt 4.0?

Это **движок условий отыгрыша** который учитывает:

1. **Тип ставки**: ординары / экспрессы 2+ / экспрессы 3+
2. **Мин. кэф**: для каждого события и общий
3. **Запрещенные рынки**: только 1X2, без азиатских тоталов и т.д.
4. **Вейджер**: от бонуса или от deposit+bonus
5. **Время**: дедлайны, мин. время между ставками

---

## 📊 Таблица условий всех БК

| БК | Тип бонуса | **Тип ставки** | **Мин. кэф** | **Вейджер** | **Дней** |
|----|------------|----------------|--------------|-------------|----------|
| **Olimp** | welcome | **Ординары** | 1.5 | 1x | 10 |
| **Olimp** | freebet | **Экспрессы 3+** | 1.5 (каждое), 3.0 (общий) | 1x | 7 |
| **Marathon** | welcome | **Экспрессы 2+** | 1.5 (каждое), 2.0 (общий) | 5x (от бонуса) | 30 |
| **Fonbet** | welcome | **Экспрессы 2-3** | 1.6 (каждое), 2.5 (общий) | 6x (от деп+бонус) | 30 |
| **1xBet** | welcome | **Экспрессы 3+** | 1.4 (каждое), 2.0 (общий) | 5x (от бонуса) | 30 |
| **Betwinner** | welcome | **Экспрессы 3+** | 1.4 (каждое), 2.0 (общий) | 5x (от бонуса) | 30 |
| **Pinnacle** | deposit | **Любые** | 1.4 | 3x (от деп+бонус) | 14 |
| **VKBet** | welcome | **Ординары** | 1.5 | 1x | 7 |
| **BetBoom** | welcome | **Экспрессы 2+** | 1.5 (каждое), 2.0 (общий) | 4x (от бонуса) | 30 |

---

## 🚀 Быстрый старт

### 1. Получение условий отыгрыша

```python
from backend.bonus import conditions_db

# Получение условий для конкретного бонуса
conditions = conditions_db.get_conditions(
    bookmaker="marathon",
    bonus_type="welcome"
)

print(f"Тип ставки: {conditions.allowed_bet_types}")
print(f"Мин. кэф: {conditions.min_odds_express_event}")
print(f"Вейджер: {conditions.wagering_multiplier}x")
print(f"Дней: {conditions.deadline_days}")
```

**Вывод:**
```
Тип ставки: [BetType.EXPRESS_2]
Мин. кэф: 1.5 (каждое событие), 2.0 (общий)
Вейджер: 5.0x (от бонуса)
Дней: 30
```

### 2. Проверка валидности ставки

```python
from backend.bonus import BetType

# Проверка: можно ли поставить ординар с кэфом 1.8?
is_valid, error = conditions.is_bet_valid(
    bet_type=BetType.SINGLE,
    odds=1.8,
    market="1X2",
    sport="football"
)

if not is_valid:
    print(f"❌ {error}")
else:
    print("✅ Ставка валидна")
```

**Вывод:**
```
❌ Тип ставки single запрещен
```

### 3. Генерация валидной ставки

```python
from backend.bonus import WageringCalculator

calc = WageringCalculator(conditions)

# Генерация экспресса для марафона
bet = calc.generate_valid_bet(
    bet_type=BetType.EXPRESS_2,
    available_events=events  # Список событий от парсеров
)

if bet:
    print(f"✅ Экспресс сгенерирован:")
    print(f"  События: {len(bet['events'])}")
    print(f"  Общий кэф: {bet['total_odds']:.2f}")
    print(f"  Валиден: {bet['is_valid']}")
```

### 4. Расчет необходимого оборота

```python
calc = WageringCalculator(conditions)

# Марафон: бонус 10,000₽, вейджер 5x от бонуса
required = calc.calculate_required_turnover(
    bonus_amount=10000,
    deposit_amount=0
)

print(f"Нужно отыграть: {required}₽")
```

**Вывод:**
```
Нужно отыграть: 50000₽
```

### 5. Симуляция отыгрыша

```python
from backend.bonus import WageringSimulator

sim = WageringSimulator(conditions)

# Симуляция 1000 итераций
result = sim.simulate(
    bonus_amount=10000,
    deposit_amount=10000,
    bankroll=20000,
    simulations=1000
)

print(f"Вероятность успеха: {result['success_rate']:.1%}")
print(f"Средний профит: {result['avg_profit']:.0f}₽")
print(f"Среднее время: {result['avg_days']:.1f} дней")
print(f"Нужно ставок: {result['avg_bets']:.0f}")
```

**Пример вывода:**
```
Вероятность успеха: 67.3%
Средний профит: 3500₽
Среднее время: 8.5 дней
Нужно ставок: 42
```

---

## 🎯 Примеры условий по БК

### Olimp — Приветственный фрибет

```python
conditions = conditions_db.get_conditions("olimp", "welcome")

# Условия:
# ✅ Ординары с кэфом от 1.5
# ✅ Рынки: 1X2, Total, Handicap
# ✅ Вейджер: 1x (просто поставить)
# ✅ Дней: 10
```

### Marathon — Приветственный бонус

```python
conditions = conditions_db.get_conditions("marathon", "welcome")

# Условия:
# ✅ Только экспрессы из 2+ событий
# ✅ Мин. кэф каждого события: 1.5
# ✅ Мин. общий кэф: 2.0
# ✅ Вейджер: 5x от суммы бонуса
# ✅ Дней: 30
# ❌ Запрещены: Asian Handicap, Correct Score
```

### Fonbet — Приветственный пакет

```python
conditions = conditions_db.get_conditions("fonbet", "welcome")

# Условия:
# ✅ Экспрессы из 2-3 событий
# ✅ Мин. кэф каждого: 1.6
# ✅ Мин. общий кэф: 2.5
# ✅ Вейджер: 6x от депозит+бонус
# ✅ Дней: 30
# ✅ Только рынки: 1X2, Total
```

### 1xBet — Приветственный бонус 200%

```python
conditions = conditions_db.get_conditions("1xbet", "welcome")

# Условия:
# ✅ Только экспрессы из 3+ событий
# ✅ Мин. кэф каждого: 1.4
# ✅ Мин. общий кэф: 2.0
# ✅ Вейджер: 5x от бонуса
# ✅ Дней: 30
# ❌ Запрещен: Asian Handicap
```

---

## 📊 Симулятор отыгрыша

### Пример: Марафон 10,000₽ бонус

```python
from backend.bonus import WageringSimulator, conditions_db

conditions = conditions_db.get_conditions("marathon", "welcome")
sim = WageringSimulator(conditions)

result = sim.simulate(
    bonus_amount=10000,
    deposit_amount=10000,
    bankroll=20000,
    simulations=1000
)

print(f"""
📊 РЕЗУЛЬТАТЫ СИМУЛЯЦИИ (1000 итераций)

✅ Вероятность успеха: {result['success_rate']:.1%}
💰 Средний профит: {result['avg_profit']:.0f}₽
📈 Макс. профит: {result['max_profit']:.0f}₽
📉 Мин. профит: {result['min_profit']:.0f}₽
⏱️ Среднее время: {result['avg_days']:.1f} дней
🎯 Нужно ставок: {result['avg_bets']:.0f}

📋 Условия:
{result['conditions_summary']}
""")
```

**Пример вывода:**
```
📊 РЕЗУЛЬТАТЫ СИМУЛЯЦИИ (1000 итераций)

✅ Вероятность успеха: 67.3%
💰 Средний профит: 3500₽
📈 Макс. профит: 12000₽
📉 Мин. профит: -20000₽
⏱️ Среднее время: 8.5 дней
🎯 Нужно ставок: 42

📋 Условия:
Типы: express_2 | Вейджер: 5.0x | Мин. кэф: 1.5 | Дней: 30
```

---

## 🎯 Стратегии отыгрыша по типам

### Стратегия 1: Ординары (Olimp, VKBet)

```python
# Условия: ординары с кэфом от 1.5, вейджер 1x
# Стратегия: одна ставка на весь бонус

stake = bonus_amount  # 20,000₽
odds = 1.5  # Минимальный

if win:
    profit = stake * odds - stake = 10,000₽
else:
    loss = stake = 20,000₽

# Вероятность успеха: ~50%
# EV: 20,000 * 0.5 * 1.5 - 20,000 * 0.5 = 5,000₽
```

### Стратегия 2: Экспрессы 2+ (Marathon, BetBoom)

```python
# Условия: экспрессы 2+, кэф каждого от 1.5, общий от 2.0
# Стратегия: экспрессы из 2 событий с кэфом ~1.7 каждое

event1_odds = 1.7
event2_odds = 1.7
total_odds = 1.7 * 1.7 = 2.89

stake = 2000  # 5% от банка
if win:
    profit = stake * total_odds - stake = 3780₽
else:
    loss = stake = 2000₽

# Нужно отыграть: 10,000 * 5 = 50,000₽
# Нужно ставок: 50,000 / 2000 = 25
# Вероятность успеха: ~45% (2 события)
```

### Стратегия 3: Экспрессы 3+ (1xBet, Betwinner, Fonbet)

```python
# Условия: экспрессы 3+, кэф каждого от 1.4, общий от 2.0
# Стратегия: экспрессы из 3 событий с кэфом ~1.5 каждое

event1_odds = 1.5
event2_odds = 1.5
event3_odds = 1.5
total_odds = 1.5 * 1.5 * 1.5 = 3.375

stake = 1500  # 5% от банка
if win:
    profit = stake * total_odds - stake = 3562₽
else:
    loss = stake = 1500₽

# Нужно отыграть: 15,000 * 5 = 75,000₽
# Нужно ставок: 75,000 / 1500 = 50
# Вероятность успеха: ~35% (3 события)
```

---

## 💡 Калькулятор времени отыгрыша

```python
from backend.bonus import WageringCalculator

calc = WageringCalculator(conditions)

# Марафон: нужно отыграть 50,000₽
required_turnover = 50000

# Средняя ставка: 2,000₽
avg_stake = 2000

# Ставок в день: 5
bets_per_day = 5

time_estimate = calc.estimate_time_to_complete(
    required_turnover=required_turnover,
    avg_stake=avg_stake,
    bets_per_day=bets_per_day
)

print(f"""
⏱️ ВРЕМЯ ОТЫГРЫША

Нужно оборот: {required_turnover}₽
Средняя ставка: {avg_stake}₽
Ставок в день: {bets_per_day}

📊 Нужно ставок: {time_estimate['bets_needed']}
📅 Дней: {time_estimate['days']}
⏰ Часов: {time_estimate['hours']}
""")
```

**Вывод:**
```
⏱️ ВРЕМЯ ОТЫГРЫША

Нужно оборот: 50,000₽
Средняя ставка: 2,000₽
Ставок в день: 5

📊 Нужно ставок: 25
📅 Дней: 5.0
⏰ Часов: 120.0
```

---

## 🎯 Интеграция в Bonus Hunt 3.0

```python
from backend.bonus import bonus_hunt_3_manager, conditions_db, WageringSimulator

# Создание плана
session = bonus_hunt_3_manager.create_session(
    user_id="user_1",
    total_budget=100000,
    existing_balances={}
)

# Для каждой БК добавляем симуляцию
for bk in session.plan.bookmakers:
    conditions = conditions_db.get_conditions(bk.bookmaker, bk.bonus_type)
    
    if conditions:
        sim = WageringSimulator(conditions)
        result = sim.simulate(
            bonus_amount=bk.max_bonus_amount,
            deposit_amount=bk.optimal_deposit,
            bankroll=bk.optimal_deposit,
            simulations=100
        )
        
        bk.simulation_result = result
        bk.success_rate = result['success_rate']
        bk.avg_days = result['avg_days']

# Вывод плана с симуляцией
for bk in session.plan.bookmakers:
    print(f"{bk.bookmaker}:")
    print(f"  Бонус: {bk.max_bonus_amount}₽")
    print(f"  Успех: {bk.success_rate:.1%}")
    print(f"  Время: {bk.avg_days:.1f} дней")
```

**Вывод:**
```
olimp:
  Бонус: 20000₽
  Успех: 85.2%
  Время: 2.5 дней

marathon:
  Бонус: 10000₽
  Успех: 67.3%
  Время: 8.5 дней

1xbet:
  Бонус: 20000₽
  Успех: 45.8%
  Время: 12.3 дней
```

---

## ✅ Чеклист использования

1. [ ] **Получить условия** для каждой БК
2. [ ] **Проверить валидность** ставки перед размещением
3. [ ] **Сгенерировать валидную ставку** (ординар или экспресс)
4. [ ] **Рассчитать оборот** для отыгрыша
5. [ ] **Запустить симуляцию** (1000 итераций)
6. [ ] **Оценить время** до завершения
7. [ ] **Отслеживать прогресс** в реальном времени

---

## 📱 Dashboard UI

```python
# В dashboard.py

st.subheader("🎁 Условия отыгрыша")

# Выбор БК
bookmaker = st.selectbox(
    "Букмекер",
    options=["olimp", "marathon", "fonbet", "1xbet", "betwinner"]
)

# Получение условий
conditions = conditions_db.get_conditions(bookmaker, "welcome")

if conditions:
    # Отображение условий
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Тип ставки", ", ".join(
            bt.value for bt in conditions.allowed_bet_types
        ))
    
    with col2:
        st.metric("Мин. кэф", f"{conditions.min_odds_express_event}")
    
    with col3:
        st.metric("Вейджер", f"{conditions.wagering_multiplier}x")
    
    # Симуляция
    st.subheader("📊 Симуляция отыгрыша")
    
    bonus_amount = st.slider("Сумма бонуса", 1000, 50000, 10000)
    bankroll = st.slider("Банк", 5000, 100000, 20000)
    
    if st.button("Запустить симуляцию"):
        sim = WageringSimulator(conditions)
        result = sim.simulate(
            bonus_amount=bonus_amount,
            deposit_amount=0,
            bankroll=bankroll,
            simulations=100
        )
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Успех", f"{result['success_rate']:.1%}")
        
        with col2:
            st.metric("Средний профит", f"{result['avg_profit']:.0f}₽")
        
        with col3:
            st.metric("Время", f"{result['avg_days']:.1f} дней")
        
        with col4:
            st.metric("Ставок", f"{result['avg_bets']:.0f}")
```

---

**🎁 BONUS HUNT 4.0: WAGERING CONDITIONS ENGINE**

*Теперь система учитывает ВСЕ условия отыгрыша!*

*Ординары, экспрессы 2+, экспрессы 3+, мин. кэфы, запрещенные рынки — всё в одном месте!* 🎯💰
