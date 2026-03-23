# 🎁 BONUS HUNT 3.0 — Max Optimizer

> **Расчет оптимального плана для МАКСИМАЛЬНОГО отыгрыша**

---

## 🎯 Что такое Bonus Hunt 3.0?

Это **умный калькулятор** который:

1. **Спрашивает сколько у тебя денег** → "У меня 100,000₽"
2. **Спрашивает текущие балансы** → "На Olimp уже 5,000₽"
3. **Рассчитывает МАКСИМУМ** → "Пополни Olimp на 15,000₽ чтобы получить 20,000₽ бонус"
4. **Дает пошаговый план** → Куда, сколько, в каком порядке

---

## 🚀 Быстрый старт

### 1. Создание сессии с расчетом

```python
from backend.bonus import bonus_hunt_3_manager

# Вопрос 1: Сколько денег есть?
total_budget = 100000  # 100,000₽

# Вопрос 2: Какие балансы уже есть?
existing_balances = {
    "olimp": 5000,      # Уже есть 5к
    "marathon": 0,      # Пусто
    "fonbet": 10000     # Уже есть 10к
}

# Создание сессии
session = bonus_hunt_3_manager.create_session(
    user_id="user_123",
    total_budget=total_budget,
    existing_balances=existing_balances
)

# Расчет плана
plan = session.plan

print(f"💰 Нужно: {plan.total_needed}₽")
print(f"🎁 Бонусы: {plan.total_bonus}₽")
print(f"💵 Профит: {plan.total_ev}₽")
print(f"⚠️ Не хватает: {plan.budget_deficit}₽")
```

### 2. Пошаговый план

```python
# Получение пошагового плана
for step in plan.steps:
    print(f"Шаг {step['step']}: {step['message']}")
```

**Вывод:**
```
Шаг 1: 💳 olimp: пополни на 15000₽ → получи 20000₽ бонус
Шаг 2: 💳 marathon: пополни на 10000₽ → получи 10000₽ бонус
Шаг 3: ✅ fonbet: на счету 10000₽. Активируй бонус!
Шаг 4: 💳 1xbet: пополни на 10000₽ → получи 20000₽ бонус
Шаг 5: 💳 betwinner: пополни на 15000₽ → получи 15000₽ бонус
Шаг 6: ⏭️ pinnacle: нужно 50000₽ (недостаточно бюджета)
Шаг 7: 🎉 Все БК профинансированы! Ожидаемый профит: 45000₽
```

### 3. Текущее действие

```python
current = session.get_current_step()

print(f"🎯 СЕЙЧАС: {current['message']}")
print(f"Приоритет: {current['priority']}")
```

**Вывод:**
```
🎯 СЕЙЧАС: 💳 olimp: пополни на 15000₽ → получи 20000₽ бонус
Приоритет: high
```

### 4. Отметка выполнения

```python
# Пополнил Olimp на 15,000₽
session.mark_step_completed()

# Обновил баланс
session.update_balance("olimp", 20000)

# Следующее действие
next_step = session.get_current_step()
print(f"➡️ ДАЛЬШЕ: {next_step['message']}")
```

### 5. Полный отчет

```python
report = session.get_text_report()
print(report)
```

**Пример отчета:**
```
🎁 ОПТИМАЛЬНЫЙ ПЛАН ОТЫГРЫША

💰 Бюджет: 100,000₽
📊 Нужно: 95,000₽
🎯 Бонусы: 95,000₽
💵 Ожидаемый профит: 67,500₽
📈 ROI: 71.1%

📋 Пошаговый план:

⏳ Шаг 1: 💳 olimp: пополни на 15000₽ → получи 20000₽ бонус
⏳ Шаг 2: 💳 marathon: пополни на 10000₽ → получи 10000₽ бонус
⏳ Шаг 3: ✅ fonbet: на счету 10000₽. Активируй бонус!
⏳ Шаг 4: 💳 1xbet: пополни на 10000₽ → получи 20000₽ бонус
⏳ Шаг 5: 💳 betwinner: пополни на 15000₽ → получи 15000₽ бонус
⏭️ Шаг 6: pinnacle: нужно 50000₽ (недостаточно бюджета)
```

---

## 📊 Таблица максимальных бонусов

| БК | Бонус | Опт. депозит | Макс. бонус | Вейджер | EV |
|----|-------|--------------|-------------|---------|-----|
| **Olimp** | 100% фрибет | 20,000₽ | 20,000₽ | 1x | 17,000₽ |
| **1xBet** | 200% | 10,000₽ | 20,000₽ | 5x | 12,000₽ |
| **Fonbet** | 100% | 15,000₽ | 15,000₽ | 6x | 10,500₽ |
| **Betwinner** | 100% | 15,000₽ | 15,000₽ | 5x | 9,750₽ |
| **Marathon** | 100% | 10,000₽ | 10,000₽ | 5x | 7,500₽ |
| **Pinnacle** | 10% | 50,000₽ | 5,000₽ | 3x | 4,000₽ |
| **VKBet** | 100% фрибет | 5,000₽ | 5,000₽ | 1x | 4,500₽ |
| **BetBoom** | 100% | 15,000₽ | 15,000₽ | 4x | 11,250₽ |

**ИТОГО:** 130,000₽ депозит → 107,000₽ бонусы → ~76,500₽ профит

---

## 🎯 Сценарии использования

### Сценарий 1: "Бюджет 50,000₽, балансов нет"

```python
session = bonus_hunt_3_manager.create_session(
    user_id="user_1",
    total_budget=50000,
    existing_balances={}
)

# План:
# 1. Olimp: 20,000₽ → 20,000₽ бонус (EV 17,000₽)
# 2. Marathon: 10,000₽ → 10,000₽ бонус (EV 7,500₽)
# 3. VKBet: 5,000₽ → 5,000₽ бонус (EV 4,500₽)
# Итого: 35,000₽ → 35,000₽ бонусы → 29,000₽ профит
# Остаток: 15,000₽ (можно добавить позже)
```

### Сценарий 2: "Бюджет 100,000₽, уже есть 10к на марафоне"

```python
session = bonus_hunt_3_manager.create_session(
    user_id="user_2",
    total_budget=100000,
    existing_balances={"marathon": 10000}
)

# План:
# 1. ✅ Marathon: на счету 10,000₽. Активируй бонус!
# 2. Olimp: 20,000₽ → 20,000₽ бонус
# 3. 1xBet: 10,000₽ → 20,000₽ бонус
# 4. Fonbet: 15,000₽ → 15,000₽ бонус
# 5. Betwinner: 15,000₽ → 15,000₽ бонус
# 6. ⏭️ Pinnacle: нужно 50,000₽ (не хватает)
# Итого: 70,000₽ → 80,000₽ бонусы → 57,000₽ профит
```

### Сценарий 3: "Бюджет 200,000₽, полные балансы"

```python
session = bonus_hunt_3_manager.create_session(
    user_id="user_3",
    total_budget=200000,
    existing_balances={
        "olimp": 20000,
        "marathon": 10000,
        "fonbet": 15000,
        "1xbet": 10000,
        "betwinner": 15000,
        "pinnacle": 50000,
        "vkbet": 5000,
        "betboom": 15000
    }
)

# План:
# ✅ Все БК уже профинансированы!
# Итого: 0₽ нужно → 107,000₽ бонусы → 76,500₽ профит
# ROI: ∞% (ничего не вкладываем)
```

---

## 💡 Калькулятор "Сколько нужно?"

```python
from backend.bonus import bonus_hunt_3_manager

# Быстрый расчет: какие бонусы доступны с бюджетом?
affordable = bonus_hunt_3_manager.get_affordable_bonuses(
    budget=50000,
    balances={"olimp": 5000}  # Уже есть 5к на олимпе
)

for bk in affordable:
    print(f"{bk['bookmaker']}: пополни {bk['needs_deposit']}₽ → {bk['bonus_amount']}₽ бонус")
```

**Вывод:**
```
olimp: пополни 15000₽ → 20000₽ бонус
marathon: пополни 10000₽ → 10000₽ бонус
vkbet: пополни 5000₽ → 5000₽ бонус
```

---

## 🎯 Интерактивный диалог с пользователем

```python
async def start_bonus_hunt(user_id: str):
    """Диалог с пользователем для создания плана"""
    
    # Вопрос 1: Сколько денег?
    print("💰 Сколько у тебя денег для отыгрыша?")
    total_budget = int(input("> "))  # Например: 100000
    
    # Вопрос 2: Какие балансы уже есть?
    print("\n📊 Какие балансы уже есть? (введи 0 если пусто)")
    balances = {}
    
    for bk_name in ["olimp", "marathon", "fonbet", "1xbet", "pinnacle"]:
        balance = int(input(f"{bk_name}: "))
        if balance > 0:
            balances[bk_name] = balance
    
    # Создание сессии
    session = bonus_hunt_3_manager.create_session(
        user_id=user_id,
        total_budget=total_budget,
        existing_balances=balances
    )
    
    # Вывод плана
    print("\n" + "="*50)
    print(session.get_text_report())
    print("="*50)
    
    return session

# Запуск
# session = await start_bonus_hunt("user_123")
```

**Пример диалога:**
```
💰 Сколько у тебя денег для отыгрыша?
> 100000

📊 Какие балансы уже есть? (введи 0 если пусто)
olimp: 5000
marathon: 0
fonbet: 10000
1xbet: 0
pinnacle: 0

==================================================
🎁 ОПТИМАЛЬНЫЙ ПЛАН ОТЫГРЫША

💰 Бюджет: 100,000₽
📊 Нужно: 90,000₽
🎯 Бонусы: 95,000₽
💵 Ожидаемый профит: 67,500₽
📈 ROI: 75.0%

📋 Пошаговый план:

⏳ Шаг 1: 💳 olimp: пополни на 15000₽ → получи 20000₽ бонус
⏳ Шаг 2: 💳 marathon: пополни на 10000₽ → получи 10000₽ бонус
⏳ Шаг 3: ✅ fonbet: на счету 10000₽. Активируй бонус!
⏳ Шаг 4: 💳 1xbet: пополни на 10000₽ → получи 20000₽ бонус
⏳ Шаг 5: 💳 betwinner: пополни на 15000₽ → получи 15000₽ бонус
⏭️ Шаг 6: pinnacle: нужно 50000₽ (недостаточно бюджета)
==================================================
```

---

## 📱 Интеграция в Telegram

```python
@dp.message(Command("bonus"))
async def cmd_bonus(message: types.Message):
    """Начало диалога для создания плана"""
    await message.answer(
        "🎁 **БОНУС ХАНТ 3.0**\n\n"
        "💰 Сколько у тебя денег для отыгрыша?\n"
        "(введи сумму в рублях)"
    )
    
    # Ожидание ответа
    await bot.register_next_step_handler(
        message,
        lambda msg: handle_budget_input(msg)
    )

def handle_budget_input(message: types.Message):
    """Обработка ввода бюджета"""
    try:
        budget = int(message.text)
        
        # Сохранение бюджета
        user_data[message.from_user.id]["budget"] = budget
        
        # Следующий вопрос
        bot.send_message(
            message.from_user.id,
            "📊 **Какие балансы уже есть?**\n\n"
            "Введи в формате:\n"
            "olimp: 5000\n"
            "marathon: 0\n"
            "fonbet: 10000"
        )
        
        await bot.register_next_step_handler(
            message,
            lambda msg: handle_balances_input(msg)
        )
        
    except ValueError:
        bot.send_message(message.from_user.id, "❌ Введи число!")

def handle_balances_input(message: types.Message):
    """Обработка ввода балансов"""
    user_id = str(message.from_user.id)
    budget = user_data[user_id]["budget"]
    
    # Парсинг балансов
    balances = {}
    for line in message.text.split("\n"):
        if ":" in line:
            bk, amount = line.split(":")
            balances[bk.strip()] = int(amount.strip())
    
    # Создание сессии
    session = bonus_hunt_3_manager.create_session(
        user_id=user_id,
        total_budget=budget,
        existing_balances=balances
    )
    
    # Отправка плана
    report = session.get_text_report()
    bot.send_message(message.from_user.id, report, parse_mode="Markdown")
```

---

## 🎯 Dashboard UI

```python
# В dashboard.py

st.subheader("🎁 Bonus Hunt 3.0 — Max Optimizer")

# Вопрос 1: Бюджет
budget = st.number_input(
    "💰 Сколько у тебя денег для отыгрыша?",
    min_value=0,
    max_value=1000000,
    step=5000,
    value=100000
)

# Вопрос 2: Балансы
st.write("📊 **Какие балансы уже есть?**")

col1, col2 = st.columns(2)
balances = {}

with col1:
    balances["olimp"] = st.number_input("Olimp", min_value=0, value=0)
    balances["marathon"] = st.number_input("Marathon", min_value=0, value=0)
    balances["fonbet"] = st.number_input("Fonbet", min_value=0, value=0)
    balances["1xbet"] = st.number_input("1xBet", min_value=0, value=0)

with col2:
    balances["betwinner"] = st.number_input("Betwinner", min_value=0, value=0)
    balances["pinnacle"] = st.number_input("Pinnacle", min_value=0, value=0)
    balances["vkbet"] = st.number_input("VKBet", min_value=0, value=0)
    balances["betboom"] = st.number_input("BetBoom", min_value=0, value=0)

# Создание сессии
if st.button("🚀 Рассчитать план"):
    session = bonus_hunt_3_manager.create_session(
        user_id="dashboard_user",
        total_budget=budget,
        existing_balances=balances
    )
    
    # Отображение плана
    plan = session.plan
    
    # Метрики
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Нужно", f"{plan.total_needed}₽")
    
    with col2:
        st.metric("Бонусы", f"{plan.total_bonus}₽")
    
    with col3:
        st.metric("Профит", f"{plan.total_ev}₽",
                 delta=f"{plan.roi:.1f}%")
    
    with col4:
        deficit = max(0, plan.budget_deficit)
        st.metric("Не хватает", f"{deficit}₽")
    
    # Пошаговый план
    st.subheader("📋 Пошаговый план")
    
    for step in plan.steps:
        if step["action"] == "deposit":
            st.warning(
                f"💳 **Шаг {step['step']}:** {step['bookmaker']}\n\n"
                f"Пополни на **{step['needs_deposit']}₽** → "
                f"получи **{step['bonus_amount']}₽** бонус"
            )
        elif step["action"] == "activate":
            st.success(
                f"✅ **Шаг {step['step']}:** {step['bookmaker']}\n\n"
                f"На счету {step['current_balance']}₽. Активируй бонус!"
            )
        elif step["action"] == "skip":
            st.error(
                f"⏭️ **Шаг {step['step']}:** {step['bookmaker']}\n\n"
                f"Нужно {step['needs_deposit']}₽ (не хватает бюджета)"
            )
```

---

## ✅ Чеклист использования

1. [ ] **Ввел бюджет** → "У меня 100,000₽"
2. [ ] **Ввел балансы** → "На Olimp 5к, на марафоне 0"
3. [ ] **Получил план** → "Пополни Olimp на 15к"
4. [ ] **Пополнил** → Отметил в системе
5. [ ] **Активировал бонус** → Начал отыгрыш
6. [ ] **Получил профит** → Вывел деньги

---

**🎁 BONUS HUNT 3.0: MAX OPTIMIZER**

*Теперь система точно знает сколько и куда пополнить для МАКСИМУМА бонусов!*

*Просто ответь на 2 вопроса и следуй плану! 💰*
