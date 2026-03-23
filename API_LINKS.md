# 📡 API ДЛЯ СКАНЕРА ВИЛОК - ВСЕ ССЫЛКИ

## 🎯 ОФИЦИАЛЬНЫЕ API БУКМЕКЕРОВ:

### 1. **Pinnacle API** (Эталон) ⭐⭐⭐⭐⭐
```
URL: https://api.pinnacle.com/v2/
Документация: https://www.pinnacle.com/en/api
Цена: Бесплатно (нужен аккаунт)
Лимиты: 100 запросов/минуту

Что дает:
✅ Реальные odds в реальном времени
✅ Prematch + Live
✅ Все виды спорта
✅ Глубокие рынки

Как получить ключ:
1. Зарегистрироваться на pinnacle.com
2. Запросить API access в поддержке
3. Получить API ключ
```

### 2. **Betfair API** (Биржа) ⭐⭐⭐⭐⭐
```
URL: https://api.betfair.com/exchange/betting/
Документация: https://www.betfair.com/exchange-api/
Цена: Бесплатно (комиссия 2-5% с выигрыша)
Лимиты: 20 запросов/секунду

Что дает:
✅ Движение рынка в реальном времени
✅ Предсказание движения odds
✅ Объемы ставок

Как получить ключ:
1. Зарегистрироваться на betfair.com
2. App Key в настройках аккаунта
```

### 3. **Marathonbet API** (Парсинг) ⭐⭐⭐⭐
```
URL: https://www.marathonbet.ru/en/betting/live
Документация: Официального API нет (парсинг JSON)
Цена: Бесплатно
Лимиты: 60 запросов/минуту

Что дает:
✅ Высокие коэффициенты
✅ Live события
✅ Популярные рынки

Как использовать:
- Прямые запросы к JSON endpoint
- См. backend/parsers/marathon.py
```

### 4. **Fonbet API** (Парсинг) ⭐⭐⭐⭐
```
URL: https://fonbet.ru
Документация: Официального API нет (парсинг)
Цена: Бесплатно
Лимиты: 60 запросов/минуту

Что дает:
✅ Российские лиги
✅ Live события
✅ Популярные рынки
```

### 5. **1xBet API** (Парсинг) ⭐⭐⭐
```
URL: https://1xbet.ru
Документация: Официального API нет (парсинг)
Цена: Бесплатно
Лимиты: 30 запросов/минуту

Что дает:
✅ Огромное количество событий
✅ Глубокие рынки
✅ Высокие лимиты
```

---

## 🌐 AGGREGATOR API (Рекомендую!):

### 6. **The Odds API** ⭐⭐⭐⭐⭐
```
URL: https://the-odds-api.com/
Документация: https://the-odds-api.com/liveapi.html
Цена: 
  - Free: 500 запросов/месяц
  - Basic: $49/месяц (50,000 запросов)
  - Pro: $189/месяц (200,000 запросов)
  - Enterprise: $499/месяц (1,000,000 запросов)

Что дает:
✅ 40+ букмекеров в одном API
✅ Prematch + Live
✅ Все виды спорта
✅ Реальное время

API Key: https://the-odds-api.com/
```

### 7. **API-Football** ⭐⭐⭐⭐⭐
```
URL: https://api-football.com/
Документация: https://www.api-football.com/documentation
Цена:
  - Free: 100 запросов/день
  - Basic: $19/месяц (10,000 запросов)
  - Pro: $79/месяц (100,000 запросов)

Что дает:
✅ 900+ лиг
✅ Live scores
✅ Статистика
✅ Составы команд

API Key: https://dashboard.api-football.com/
```

### 8. **SportMonks** ⭐⭐⭐⭐
```
URL: https://www.sportmonks.com/
Документация: https://docs.sportmonks.com/
Цена:
  - Free: 180 запросов/час
  - Starter: $9/месяц
  - Basic: $29/месяц
  - Pro: $79/месяц

Что дает:
✅ Football API
✅ Live scores
✅ Статистика
✅ Predictions

API Key: https://www.sportmonks.com/pricing/
```

### 9. **BetsAPI** ⭐⭐⭐⭐
```
URL: https://betsapi.com/
Документация: https://betsapi.com/api
Цена:
  - Free: 50 запросов/день
  - Plan 1: $49/месяц (500,000 запросов)
  - Plan 2: $99/месяц (1,500,000 запросов)

Что дает:
✅ Live scores
✅ Odds comparison
✅ Statistics
✅ 60+ видов спорта

API Key: https://betsapi.com/
```

### 10. **Unabet** ⭐⭐⭐⭐
```
URL: http://www.unabet.eu/
Документация: http://www.unabet.eu/
Цена: $99-299/месяц

Что дает:
✅ Odds от 100+ БК
✅ Prematch + Live
✅ Все виды спорта
✅ Real-time
```

---

## 🎯 РЕКОМЕНДАЦИИ ДЛЯ СТАРТА:

### Бесплатный старт:
```
1. The Odds API (Free tier) - 500 запросов/месяц
2. API-Football (Free tier) - 100 запросов/день
3. Парсинг Marathon/Fonbet - бесплатно
```

### Платный старт ($50-100/месяц):
```
1. The Odds API (Basic) - $49/месяц
2. API-Football (Basic) - $19/месяц
3. Парсинг БК - бесплатно
ИТОГО: ~$70/месяц
```

### PRO уровень ($200-500/месяц):
```
1. The Odds API (Pro) - $189/месяц
2. SportMonks (Pro) - $79/месяц
3. BetsAPI (Plan 1) - $49/месяц
4. Pinnacle API - бесплатно
ИТОГО: ~$320/месяц
```

---

## 🔥 БЫСТРЫЙ СТАРТ:

### 1. The Odds API (Рекомендую!):
```bash
# Регистрация
https://the-odds-api.com/

# Получить API ключ
Email → Confirm → API Key

# Тестовый запрос
curl "https://api.the-odds-api.com/v4/sports/upcoming/odds?apiKey=YOUR_KEY&regions=eu&markets=h2h"
```

### 2. API-Football:
```bash
# Регистрация
https://dashboard.api-football.com/

# Получить API ключ
Sign up → Dashboard → API Key

# Тестовый запрос
curl "https://v3.football.api-sports.io/fixtures?live=all" \
  -H "x-apisports-key: YOUR_KEY"
```

### 3. BetsAPI:
```bash
# Регистрация
https://betsapi.com/

# Получить API ключ
Register → API Key

# Тестовый запрос
curl "https://api.betsapi.com/v1/inplay_events?sport_id=1&token=YOUR_TOKEN"
```

---

## 📊 СРАВНЕНИЕ API:

| API | Цена | БК | Запросы | Live | Рекомендация |
|-----|------|-----|---------|------|--------------|
| **The Odds API** | $49/мес | 40+ | 50K/мес | ✅ | ⭐⭐⭐⭐⭐ |
| **API-Football** | $19/мес | N/A | 10K/мес | ✅ | ⭐⭐⭐⭐⭐ |
| **BetsAPI** | $49/мес | N/A | 500K/мес | ✅ | ⭐⭐⭐⭐ |
| **SportMonks** | $79/мес | N/A | 100K/мес | ✅ | ⭐⭐⭐⭐ |
| **Pinnacle API** | Бесплатно | 1 | 100/мин | ✅ | ⭐⭐⭐⭐⭐ |
| **Парсинг** | Бесплатно | Все | 60/мин | ⚠️ | ⭐⭐⭐ |

---

## 🎯 МОИ РЕКОМЕНДАЦИИ:

### Для старта (Бесплатно):
```
1. Pinnacle API (официальный)
2. Парсинг Marathon/Fonbet
3. The Odds API (Free tier)
```

### Для работы ($70/месяц):
```
1. The Odds API (Basic) - $49
2. API-Football (Basic) - $19
3. Парсинг БК - бесплатно
```

### Для PRO ($320/месяц):
```
1. The Odds API (Pro) - $189
2. SportMonks (Pro) - $79
3. BetsAPI (Plan 1) - $49
4. Pinnacle API - бесплатно
```

---

## 📖 ДОКУМЕНТАЦИЯ:

### The Odds API:
- Docs: https://the-odds-api.com/liveapi.html
- Examples: https://the-odds-api.com/examples.html
- SDK: https://github.com/the-odds-api

### API-Football:
- Docs: https://www.api-football.com/documentation
- Examples: https://www.api-football.com/documentation-v3
- SDK: https://www.api-football.com/documentation-v3

### BetsAPI:
- Docs: https://betsapi.com/api
- Examples: https://betsapi.com/api
- SDK: N/A

---

**GHOST IMPERIUM v1.0**

*© 2026 Ghost Imperium Team*
