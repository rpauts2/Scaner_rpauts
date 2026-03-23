# 🎁 BONUS HUNT 2.0 — Полная Автоматизация

> **Система полного ведения: от регистрации до вывода**

---

## 🎯 Что такое Bonus Hunt 2.0?

Это **полностью автоматизированная система** для отыгрыша бонусов всех БК:

1. **Создаешь сессию** → система дает план по всем БК
2. **Регаешься/депаешь** → отмечаешь в системе
3. **Авто-отыгрыш** → система ведет по шагам
4. **Мониторинг балансов** → "Пополни Марафон, выведи с Фонбета"
5. **Ребалансировка** → авто-перераспределение средств
6. **Вывод прибыли** → когда все отыграно

---

## 🚀 Быстрый старт

### 1. Создание охоты за бонусами

```python
from backend.bonus import bonus_hunt_controller

# Создание новой охоты с бюджетом 100,000₽
session = bonus_hunt_controller.create_new_hunt(
    user_id="user_123",
    budget=100000
)

print(f"Создана охота: {session.id}")
print(f"Планируется бонусов: {len(session.bookmakers)}")
print(f"Ожидаемый профит: {session.expected_profit}₽")
```

### 2. Получение плана по БК

```python
# Очередь регистрации
queue = bonus_hunt_controller.planner.get_registration_queue(session)

for bk in queue:
    print(f"📍 {bk['bookmaker']}: {bk['bonus_name']}")
    print(f"   Бонус: {bk['bonus_amount']}₽")
    print(f"   Депозит: {bk['recommended_deposit']}₽")
    print(f"   Приоритет: {bk['priority']}")
```

**Вывод:**
```
📍 fonbet: Приветственный пакет
   Бонус: 15000₽
   Депозит: 15000₽
   Приоритет: high

📍 marathon: Приветственный бонус
   Бонус: 10000₽
   Депозит: 10000₽
   Приоритет: high

📍 olimp: Приветственный фрибет
   Бонус: 1000₽
   Депозит: 1000₽
   Приоритет: medium
```

### 3. Отметка о регистрации и депозите

```python
# Пользователь зарегистрировался в Марафоне
bonus_hunt_controller.mark_registered(
    session_id=session.id,
    bookmaker="marathon"
)

# Пользователь внес депозит 10,000₽
bonus_hunt_controller.mark_deposited(
    session_id=session.id,
    bookmaker="marathon",
    amount=10000
)

# Обновление баланса (после депозита)
bonus_hunt_controller.update_balance(
    session_id=session.id,
    bookmaker="marathon",
    balance=10000
)
```

### 4. Получение следующего действия

```python
action = bonus_hunt_controller.get_next_action(session.id)

print(f"Тип: {action['type']}")
print(f"Приоритет: {action['priority']}")
print(f"Сообщение: {action['message']}")
```

**Примеры вывода:**
```
Тип: register
Приоритет: medium
Сообщение: Зарегистрируйтесь в fonbet и внесите 15000₽

Тип: deposit_required
Приоритет: high
Сообщение: Пополните marathon на 5000₽

Тип: wager
Приоритет: low
Сообщение: Отгрыш в fonbet: 45.2%
```

### 5. Мониторинг балансов и ребалансировка

```python
status = bonus_hunt_controller.get_hunt_status(session.id)

# Проверка алертов
if status['balance_alerts']:
    print("⚠️ Требуют внимания:")
    for alert in status['balance_alerts']:
        print(f"  • {alert['message']}")

# План ребалансировки
if status['rebalance_plan']:
    plan = status['rebalance_plan']
    
    if plan['deposits']:
        print("\n💳 Нужно пополнить:")
        for dep in plan['deposits']:
            print(f"  • {dep['bookmaker']}: {dep['amount']}₽")
    
    if plan['withdrawals']:
        print("\n💸 Можно вывести:")
        for wd in plan['withdrawals']:
            print(f"  • {wd['bookmaker']}: {wd['amount']}₽")
    
    if plan['transfers']:
        print("\n🔄 Перевести между БК:")
        for tr in plan['transfers']:
            print(f"  • {tr['from']} → {tr['to']}: {tr['amount']}₽")
```

**Пример вывода:**
```
⚠️ Требуют внимания:
  • marathon: баланс 500₽. Нужно 5000₽ для отыгрыша

💳 Нужно пополнить:
  • marathon: 5000₽

💸 Можно вывести:
  • fonbet: 12000₽

🔄 Перевести между БК:
  • fonbet → marathon: 5000₽
```

### 6. Полный отчет

```python
report = bonus_hunt_controller.get_full_report(session.id)
print(report)
```

**Пример отчета:**
```
🎁 ОТЧЕТ ПО БОНУСАМ

📊 Прогресс: 2/6 (33.3%)

💰 Финансы:
• Депонировано: 50000₽
• Отгрызано: 35000₽
• Выведено: 0₽
• Ожидаемый профит: 37500₽

📋 Букмекеры:
✅ fonbet: Приветственный пакет (15000₽)
✅ marathon: Приветственный бонус (10000₽)
⏳ olimp: Приветственный фрибет (1000₽)
⏳ pinnacle: Депозитный бонус 10% (5000₽)
⭕ betwinner: Приветственный пакет 100% (15000₽)
⭕ 1xbet: Приветственный бонус 200% (20000₽)

⚠️ Требуют внимания:
• marathon: баланс 500₽. Нужно 5000₽ для отыгрыша

💳 Нужно пополнить:
• marathon: 5000₽

💸 Можно вывести:
• fonbet: 12000₽
```

---

## 🎯 Сценарии использования

### Сценарий 1: "Новый пользователь с бюджетом 100к"

```python
# Создание охоты
session = bonus_hunt_controller.create_new_hunt(
    user_id="new_user_1",
    budget=100000
)

# План:
# 1. Fonbet: 15,000₽ → бонус 15,000₽
# 2. Marathon: 10,000₽ → бонус 10,000₽
# 3. Olimp: 1,000₽ → бонус 1,000₽
# 4. Pinnacle: 50,000₽ → бонус 5,000₽ (10%)
# 5. Betwinner: 15,000₽ → бонус 15,000₽
# 6. 1xBet: 9,000₽ → бонус 18,000₽ (200%)

# Итого: 100,000₽ депозит → 64,000₽ бонусы
# Ожидаемый профит: ~48,000₽ (75% EV)
```

### Сценарий 2: "Ребалансировка в процессе"

```python
# Ситуация:
# - Fonbet: отыграл, баланс 17,000₽ (можно вывести 12,000₽)
# - Marathon: отыгрыш 50%, баланс 500₽ (нужно 5,000₽)
# - Olimp: ждет депозита

# Получение плана ребалансировки
status = bonus_hunt_controller.get_hunt_status(session.id)
rebalance = status['rebalance_plan']

# Действия:
# 1. Вывести 12,000₽ с Fonbet
# 2. Внести 5,000₽ на Marathon (из выведенных)
# 3. Внести 1,000₽ на Olimp (из выведенных)
# 4. Остаток 5,000₽ — чистый профит
```

### Сценарий 3: "Аварийное пополнение"

```python
# Ситуация:
# - Все БК отыгрывают
# - На Marathon закончились деньги (баланс 0₽)
# - Нужно срочно пополнить для продолжения отыгрыша

action = bonus_hunt_controller.get_next_action(session.id)

if action['type'] == 'deposit_required':
    print(f"❗ СРОЧНО: {action['message']}")
    
    # Отправка уведомления в Telegram
    await telegram_bot.send_message(
        f"⚠️ Требуется пополнение!\n\n"
        f"{action['bookmaker']}: {action['amount']}₽\n"
        f"Причина: {action['reason']}"
    )
```

---

## 📊 Интеграция с Dashboard

```python
# В dashboard.py добавь:

st.subheader("🎁 Bonus Hunt 2.0")

# Создание новой охоты
with st.expander("➕ Новая охота за бонусами"):
    user_id = st.text_input("ID пользователя")
    budget = st.number_input("Бюджет (₽)", min_value=10000, max_value=1000000, step=10000)
    
    if st.button("Создать охоту"):
        session = bonus_hunt_controller.create_new_hunt(user_id, budget)
        st.success(f"Создана охота: {session.id}")
        st.rerun()

# Выбор активной охоты
session_id = st.selectbox(
    "Активная охота",
    options=list(bonus_hunt_controller.active_sessions.keys())
)

if session_id:
    status = bonus_hunt_controller.get_hunt_status(session_id)
    
    # Прогресс бар
    st.progress(status['progress']['percent'] / 100)
    st.write(f"Прогресс: {status['progress']['completed']}/{status['progress']['total']} БК")
    
    # Финансы
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Депонировано", f"{status['finances']['deposited']:.0f}₽")
    
    with col2:
        st.metric("Отгрызано", f"{status['finances']['wagered']:.0f}₽")
    
    with col3:
        st.metric("Выведено", f"{status['finances']['withdrawn']:.0f}₽")
    
    with col4:
        st.metric("Ожидаемый профит", f"{status['finances']['expected_profit']:.0f}₽")
    
    # Список БК
    st.subheader("📋 Букмекеры")
    
    for bk in status['bookmakers']:
        with st.expander(f"{bk['name']} - {bk['bonus']}"):
            st.write(f"**Бонус:** {bk['amount']}₽")
            st.write(f"**Статус:** {bk['status']}")
            
            if bk.get('progress'):
                st.progress(bk['progress'])
                st.write(f"Прогресс отыгрыша: {bk['progress']:.1%}")
    
    # Алерты и рекомендации
    if status['balance_alerts']:
        st.subheader("⚠️ Требуют внимания")
        for alert in status['balance_alerts']:
            st.error(alert['message'])
    
    if status['rebalance_plan']:
        st.subheader("💡 Рекомендации")
        
        plan = status['rebalance_plan']
        
        if plan['deposits']:
            for dep in plan['deposits']:
                st.warning(f"💳 Пополните {dep['bookmaker']} на {dep['amount']}₽")
        
        if plan['withdrawals']:
            for wd in plan['withdrawals']:
                st.success(f"💸 Выведите {wd['amount']}₽ из {wd['bookmaker']}")
        
        if plan['transfers']:
            for tr in plan['transfers']:
                st.info(f"🔄 Переведите {tr['amount']}₽ из {tr['from']} в {tr['to']}")
    
    # Следующее действие
    next_action = bonus_hunt_controller.get_next_action(session_id)
    
    if next_action:
        st.subheader("🎯 Следующее действие")
        
        priority_color = {
            "high": "🔴",
            "medium": "🟡",
            "low": "🟢"
        }
        
        st.write(f"{priority_color.get(next_action['priority'], '⚪')} {next_action['message']}")
```

---

## 💰 Таблица бонусов всех БК

| БК | Бонус | Тип | Депозит | Бонус | Вейджер | EV |
|----|-------|-----|---------|-------|---------|-----|
| **Fonbet** | Приветственный пакет | welcome | 15,000₽ | 15,000₽ | 6x | 10,500₽ |
| **Marathon** | Приветственный | welcome | 10,000₽ | 10,000₽ | 5x | 7,500₽ |
| **1xBet** | 200% на первый | welcome | 10,000₽ | 20,000₽ | 5x | 12,000₽ |
| **Betwinner** | 100% на первый | welcome | 15,000₽ | 15,000₽ | 5x | 9,750₽ |
| **Pinnacle** | Депозитный 10% | deposit | 50,000₽ | 5,000₽ | 3x | 4,000₽ |
| **Olimp** | Фрибет | freebet | 1,000₽ | 1,000₽ | 1x | 850₽ |

**Итого:** 101,000₽ депозит → 66,000₽ бонусы → ~44,600₽ профит

---

## 🎯 Пошаговый план отыгрыша

### Шаг 1: Регистрация (День 1-2)
```
1. Fonbet → регистарция → депозит 15,000₽
2. Marathon → регистрация → депозит 10,000₽
3. 1xBet → регистрация → депозит 10,000₽
4. Betwinner → регистрация → депозит 15,000₽
5. Pinnacle → регистрация → депозит 50,000₽
6. Olimp → регистрация → депозит 1,000₽
```

### Шаг 2: Активация бонусов (День 2-3)
```
1. Активировать все приветственные бонусы
2. Проверить условия отыгрыша
3. Начать отыгрыш с самых высоких EV
```

### Шаг 3: Отгрыш (День 3-15)
```
Ежедневный отыгрыш:
- Ставки 1,000-3,000₽ на кэф 1.5-2.0
- Мониторинг балансов
- Ребалансировка при необходимости
```

### Шаг 4: Вывод (День 15-30)
```
По мере отыгрыша:
- Вывод прибыли с завершенных БК
- Перераспределение на активные
- Фиксация общего профита
```

---

## ✅ Чеклист запуска

- [x] **Создание охоты** — план по всем БК
- [x] **Отметка регистрации** — трекинг по каждой БК
- [x] **Отметка депозита** — учет внесенных средств
- [x] **Мониторинг балансов** — обновление в реальном времени
- [x] **Ребалансировка** — авто-рекомендации
- [x] **Следующее действие** — пошаговое ведение
- [x] **Полный отчет** — статус по всем БК

---

## 🚀 Интеграция в Telegram Web App

```python
# В telegram_webapp.py добавь:

@self.dp.message(Command("bonus"))
async def cmd_bonus(message: types.Message):
    """Команда /bonus — статус охоты за бонусами"""
    if not bonus_hunt_controller.active_sessions:
        await message.answer("❌ Нет активных охот")
        return
    
    # Получение последней сессии
    session_id = list(bonus_hunt_controller.active_sessions.keys())[-1]
    report = bonus_hunt_controller.get_full_report(session_id)
    
    await message.answer(report, parse_mode="Markdown")

@self.dp.callback_query(lambda c: c.data.startswith("bonus_action"))
async def callback_bonus_action(callback: types.CallbackQuery):
    """Получение следующего действия"""
    session_id = callback.data.split(":")[1]
    action = bonus_hunt_controller.get_next_action(session_id)
    
    await callback.message.answer(
        f"{action['priority']}\n{action['message']}",
        parse_mode="Markdown"
    )
```

---

**🎁 BONUS HUNT 2.0: ПОЛНАЯ АВТОМАТИЗАЦИЯ**

*Теперь система ведет тебя от регистрации до вывода!*

*Просто следуй инструкциям и выводи профит! 💰*
