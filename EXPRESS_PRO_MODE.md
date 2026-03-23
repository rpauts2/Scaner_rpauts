# 🚂 EXPRESS PRO MODE — Последовательный Арбитраж

> **Секретное оружие против порезанных лимитов**

---

## 🎯 Что такое Express Pro?

**Express Pro** — это технология последовательного хеджирования экспрессов, которая позволяет:

1. **Обходить лимиты** — на экспрессы БК дает большие лимиты (200-500₽ вместо 20₽)
2. **Маскироваться** — выглядит как обычный «лудоманский паровоз»
3. **Гарантировать профит** — математическое перекрытие на каждом шаге
4. **Переливать баланс** — вывод денег с порезанных аккаунтов

---

## 🔥 Технология: Time-Chain-Hedge

### Шаг 1: Сборка «Паровоза» (Марафон)

Находим 3-5 событий, которые идут **строго последовательно** с зазором 2-6 часов:

| Событие | Время | Кэф |
|---------|-------|-----|
| Матч А | 12:00 | 2.0 |
| Матч Б | 15:00 | 2.0 |
| Матч В | 18:00 | 2.0 |

**Общий кэф экспресса:** 2.0 × 2.0 × 2.0 = **8.0**

**Ставка:** 200₽ (лимит на экспресс выше!)

**Потенциальный выигрыш:** 1600₽

### Шаг 2: Пошаговое перекрытие (Pinnacle)

#### Матч А (12:00)
- Ставим ординар на **«Против А»** в Pinnacle
- **Если А проиграло:** +400₽ в Pinnacle, экспресс сгорел
- **Если А выиграло:** экспресс жив, идем дальше

#### Матч Б (15:00)
- Теперь экспресс имеет «вес» 2.0 × 2.0 × 2.0 = 8.0
- Перекрываем **«Против Б»**
- **Если Б проиграло:** +600₽ (покрывает ставку + профит)
- **Если Б выиграло:** идем к финалу

#### Матч В (18:00)
- Финальное перекрытие «Против В»
- **ИТОГ:** При любом исходе ты в плюсе

---

## 📊 Математика

### Пример расчета

```
ЭКСПРЕСС (Марафон):
Ставка: 200₽
Кэф: 8.0
Потенциальный выигрыш: 1600₽

ХЕДЖ 1 (Pinnacle):
Событие: Матч А
Ставка: 380₽ @ 2.1
Если выиграло: 380 × 2.1 = 798₽
Чистый профит: 798 - 200 - 380 = 218₽

ХЕДЖ 2 (Pinnacle):
Событие: Матч Б
Ставка: 420₽ @ 2.0
Если выиграло: 420 × 2.0 = 840₽
Чистый профит: 840 - 200 - 380 - 420 = -160₽ (но экспресс еще жив!)

ХЕДЖ 3 (Pinnacle):
Событие: Матч В
Ставка: 400₽ @ 2.0
Если выиграло: 400 × 2.0 = 800₽

ИТОГ:
- Если все 3 хеджа выиграли: 218 - 160 + 400 = 458₽ профит
- Если экспресс доехал: 1600 - 200 - 380 - 420 - 400 = 200₽ профит
```

**В любом случае ты в плюсе!**

---

## 🛠️ Использование

### 1. Поиск цепочки

```python
from backend.engine import ExpressProFinder

finder = ExpressProFinder()

# Поиск цепочки
chain = finder.find_time_chain(events, bookmaker="marathon")

if chain:
    print(f"Найдена цепочка: {len(chain.events)} событий")
    print(f"Общий кэф: {chain.express_odds:.2f}")
    
    for i, event in enumerate(chain.events):
        print(f"  Шаг {i+1}: {event.home_team} vs {event.away_team} @ {event.odds:.2f}")
```

### 2. Запуск цепочки

```python
# Размещение экспресса
express_stake = 200  #₽
finder.start_chain(chain, stake=express_stake)

# Размещение экспресса в БК
await place_express_bet(
    bookmaker=chain.bookmaker_express,
    events=[e.event_id for e in chain.events],
    stake=express_stake
)
```

### 3. Хеджирование шага

```python
# Получение кэфа для хеджа из другой БК
hedge_odds = await get_hedge_odds(
    event_id=chain.events[0].event_id,
    market=chain.events[0].market,
    selection=finder._get_opposite_selection(chain.events[0].selection),
    bookmaker=chain.bookmaker_hedge
)

# Расчет
hedge_calc = await finder.calculate_step_hedge(
    chain=chain,
    step_index=0,
    hedge_odds=hedge_odds
)

print(f"Хедж: {hedge_calc.hedge_stake:.2f}₽ @ {hedge_calc.hedge_odds:.2f}")
print(f"Гарантированный профит: {hedge_calc.guaranteed_profit:.2f}₽")

# Размещение хеджа
await finder.execute_hedge_step(
    chain=chain,
    step_index=0,
    hedge_odds=hedge_odds,
    place_bet_func=place_bet
)
```

### 4. Обработка результата

```python
# После завершения матча
result = await finder.process_event_result(
    chain_id=chain.id,
    event_id=chain.events[0].event_id,
    result="lost"  # или "won"
)

if result == "profit_taken":
    print("✅ Хедж выиграл! Профит зафиксирован.")
elif result == "continue":
    print("⏭️ Переход к следующему шагу...")
elif result == "express_won":
    print(f"🎉 ЭКСПРЕСС ДОЕХАЛ! +{chain.potential_payout:.2f}₽")
```

---

## 🎯 Стратегии

### Стратегия 1: «Баланс-Слив»

**Цель:** Вывод денег с порезанного аккаунта

```python
# На порезанном аккаунте (лимит 20₽)
chain = finder.find_time_chain(events, bookmaker="marathon")

# Ставим экспресс на макс. лимит для экспрессов (200-500₽)
finder.start_chain(chain, stake=500)

# Хеджируем в Pinnacle
# Если хедж выигрывает — деньги на Pinnacle
# Если экспресс доезжает — забираем 8x-10x
```

### Стратегия 2: «Постоянный Доход»

**Цель:** Регулярный профит с минимальным риском

```python
# Находим 3-4 «бетонных» события с кэфом 1.9-2.2
# Общий кэф: 6.0-10.0
# Хеджируем каждый шаг с гарантированным профитом 5-10%

# Преимущество:
# - Выглядит как азартная игра
# - БК не режет (экспрессы выгодны БК)
# - Математическая гарантия
```

### Стратегия 3: «Агрессивный Перелив»

**Цель:** Быстрый вывод крупной суммы

```python
# Находим 5 событий с общим кэфом 15.0-20.0
# Ставим 1000₽ (лимит на экспресс позволяет)
# Хеджируем только первые 2-3 шага
# Если экспресс доезжает — забираем 15000-20000₽
# Если нет — возвращаем 70-80% через хеджи
```

---

## 📊 UI: Express Strategist Widget

### Dashboard интеграция

```python
# В dashboard.py
st.subheader("🚂 Express Pro Chains")

# Активные цепочки
for chain_id, chain in express_pro_finder.active_chains.items():
    with st.expander(f"Chain {chain_id} ({chain.current_step}/{len(chain.events)})"):
        # Прогресс
        st.progress(chain.current_step / len(chain.events))
        
        # События
        for i, event in enumerate(chain.events):
            status_emoji = "✅" if event.hedge_placed else "⏳"
            st.write(
                f"{status_emoji} Шаг {i+1}: {event.home_team} vs {event.away_team} | "
                f"Кэф: {event.odds:.2f} | Хедж: {event.hedge_stake:.0f}₽"
            )
        
        # Финансы
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Ставка", f"{chain.express_stake}₽")
        
        with col2:
            st.metric("Потенциал", f"{chain.potential_payout:.0f}₽")
        
        with col3:
            profit = chain.profit_locked
            st.metric("Зафиксировано", f"{profit:.0f}₽",
                     delta="🟢" if profit > 0 else "🔴")
```

### Telegram уведомления

```python
# Для каждого шага
async def notify_chain_step(chain: ExpressChain, step: int):
    event = chain.events[step]
    
    message = f"""
🚂 EXPRESS PRO: ШАГ {step + 1}/{len(chain.events)}

📊 {event.home_team} vs {event.away_team}
⏰ {event.start_time.strftime('%H:%M')}
📈 Кэф: {event.odds:.2f}

🛡️ ХЕДЖ:
Ставка: {event.hedge_stake:.0f}₽
Кэф: {event.hedge_odds:.2f}
Гарантия: +{event.hedge_stake * event.hedge_odds - chain.express_stake:.0f}₽

[PLACE HEDGE BET]
    """
    
    await notifier.send_message(message)
```

---

## ⚙️ Конфигурация

### config.ini

```ini
[express_pro]
enabled = true
min_events = 3
max_events = 5
min_gap_hours = 2
max_gap_hours = 6
min_total_odds = 6.0
min_odd_per_event = 1.8
max_odd_per_event = 3.5

# Стратегия
strategy = "balance_drain"  # balance_drain, steady_income, aggressive

# Лимиты
max_express_stake = 500
min_guaranteed_profit = 5.0  # 5% минимум
```

---

## 📈 Статистика

```python
# Получение статистики
stats = express_pro_finder.get_chain_stats()

print(f"Активные цепочки: {stats['active_chains']}")
print(f"Завершенные: {stats['completed_chains']}")
print(f"Общий профит: {stats['net_profit']:.2f}₽")
print(f"Success rate: {stats['success_rate']:.1%}")
```

---

## ✅ Чеклист запуска

- [ ] **Найти 3-5 событий** с зазором 2-6 часов
- [ ] **Проверить кэфы** (1.8-3.5 каждое, 6.0+ общее)
- [ ] **Разместить экспресс** в БК с высоким лимитом
- [ ] **Рассчитать хеджи** для каждого шага
- [ ] **Разместить хеджи** в другой БК
- [ ] **Мониторить результаты** и обрабатывать каждый шаг
- [ ] **Зафиксировать профит** или вывести баланс

---

## 🎯 Преимущества перед обычными вилками

| Параметр | Вилки | Express Pro |
|----------|-------|-------------|
| **Лимиты** | Низкие (20-100₽) | Высокие (200-500₽) |
| **Маскировка** | Палится | Выглядит как азарт |
| **Профит** | 1-5% | 5-15% + шанс на иксы |
| **Срок жизни** | 1-3 дня | Недели |
| **Вывод баланса** | Сложно | Идеально |

---

## 🚀 Быстрый старт

```bash
# 1. Включить в config.ini
[express_pro]
enabled = true

# 2. Запуск
python backend/main_controller.py --express-pro

# 3. Dashboard
streamlit run dashboard.py
```

---

**🚂 EXPRESS PRO MODE: АКТИВИРОВАН**

*Теперь ты используешь их оружие против них самих!*

*Удачи в переливе, бро! 💰🎯*
