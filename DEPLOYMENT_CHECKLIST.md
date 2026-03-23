# 🚀 ULTIMATE DEPLOYMENT CHECKLIST
## Финальный чеклист перед запуском в бой

---

## ⚠️ ПРЕ-ЗАПУСК (Обязательно!)

### 1. Конфигурация и секреты
- [ ] Создан `.env` файл с API ключами
- [ ] 2Captcha/Anti-Captcha токен протестирован
- [ ] Telegram bot token получен от @BotFather
- [ ] Chat ID для уведомлений получен
- [ ] Redis пароль установлен (не дефолтный)

### 2. Прокси инфраструктура
- [ ] Куплены резидентские прокси (1 аккаунт = 1 прокси)
- [ ] Все прокси проверены: `curl --proxy http://user:pass@host:port ifconfig.me`
- [ ] Geo-Match настроен (Москва аккаунта = Москва прокси)
- [ ] Резервные прокси наготове (20% запас)

### 3. Аккаунты БК
- [ ] Аккаунты зарегистрированы с разных IP
- [ ] Верификация пройдена на всех аккаунтах
- [ ] Депозиты распределены согласно стратегии
- [ ] Минимальные ставки протестированы вручную

### 4. Банк-менеджмент
- [ ] KellyConfig установлен на 0.25 (Quarter-Kelly)
- [ ] Min stake установлен в 100-500₽ (не жадничать!)
- [ ] Max stake percent ≤ 5% на старте
- [ ] Auto-rebalance включен

---

## 🔥 ЗАПУСК (По шагам)

### Шаг 1: Redis
```bash
# Проверка
docker run -d -p 6379:6379 --name vilki-redis redis:latest

# Тест подключения
redis-cli ping
# Должен вернуть: PONG
```
- [ ] Redis запущен
- [ ] Connection test: ✅

### Шаг 2: Установка зависимостей
```bash
pip install -r requirements.txt
playwright install chromium
playwright install-deps chromium
```
- [ ] Все пакеты установлены
- [ ] Chromium загружен
- [ ] System dependencies установлены

### Шаг 3: Тестовый прогон (1 аккаунт)
```bash
# Запуск в режиме отладки
python backend/main.py --debug --single-account
```
- [ ] Парсеры подключились к БК
- [ ] Вилки находятся (хотя бы 1-2 в минуту)
- [ ] Mapping работает (совпадения >90%)
- [ ] Redis сохраняет данные

### Шаг 4: Captcha тест
```python
from backend.captcha import CaptchaSolver, CaptchaConfig

solver = CaptchaSolver(CaptchaConfig(service="2captcha", api_key="YOUR_KEY"))
await solver.initialize()

# Тест на реальной капче
stats = solver.get_stats()
print(f"Success rate: {stats['success_rate']:.2%}")
```
- [ ] API ключ работает
- [ ] Success rate ≥ 80%
- [ ] Средняя скорость решения < 30 сек

### Шаг 5: Bankroll тест
```python
from backend.bankroll import SmartBankrollManager, KellyConfig

manager = SmartBankrollManager(KellyConfig(kelly_fraction=0.25))
manager.add_bookmaker("test_bk", 10000)

stake = manager.calculate_kelly_stake("test_bk", odds=2.0, win_probability=0.55)
print(f"Recommended stake: {stake}")
```
- [ ] Келли рассчитывает корректно
- [ ] Stake в пределах min/max
- [ ] Баланс обновляется после record_bet()

### Шаг 6: Anti-Pattern тест
```python
from backend.antipattern import AntiPatternEngine, ActivityConfig

engine = AntiPatternEngine(ActivityConfig())
delay = await engine.get_next_bet_delay()
print(f"Next bet in: {delay/60:.1f} minutes")
```
- [ ] Задержки генерируются
- [ ] Состояния меняются (ACTIVE → BREAK → SLEEP)
- [ ] Лимиты соблюдаются (20/час, 100/день)

### Шаг 7: Dashboard тест
```bash
streamlit run dashboard.py --server.port=8501
```
- [ ] Dashboard открывается в браузере
- [ ] Данные обновляются
- [ ] Графики рисуются

### Шаг 8: Telegram тест
```python
from backend.notifications import NotificationManager, TelegramConfig

notifier = NotificationManager(TelegramConfig(token="...", chat_id="..."))
await notifier.initialize()
await notifier.send_message("🔔 Тестовое сообщение")
```
- [ ] Сообщение пришло
- [ ] Картинки/форматирование работают

---

## 🎯 ПРОДАКШЕН ЗАПУСК

### Вариант A: Docker (Рекомендуется)
```bash
# Сборка
docker-compose build

# Запуск
docker-compose up -d

# Проверка логов
docker-compose logs -f scanner

# Масштабирование
docker-compose up -d --scale scanner=5
```
- [ ] Все контейнеры в статусе `healthy`
- [ ] Логи чистые (нет критических ошибок)
- [ ] Dashboard доступен на порту 8501

### Вариант B: Native Python
```bash
# Запуск сканера
python backend/main.py

# В новом терминале - Dashboard
streamlit run dashboard.py

# В новом терминале - Desktop клиент
cd desktop && npm start
```
- [ ] Сканер работает без ошибок
- [ ] Dashboard показывает данные
- [ ] Desktop клиент подключен

---

## 📊 МОНТОРИНГ (Первые 24 часа)

### Чек-лист мониторинга
- [ ] **Час 1**: Проверять каждые 15 минут
  - [ ] Вилки находятся
  - [ ] Ставки размещаются
  - [ ] Капчи решаются
  - [ ] Ошибок нет

- [ ] **Часы 2-6**: Проверять каждые 30 минут
  - [ ] ROI в пределах 1-3%
  - [ ] Балансы обновляются
  - [ ] Anti-Pattern работает (есть паузы)

- [ ] **Часы 6-24**: Проверять каждые 2 часа
  - [ ] Статистика копится
  - [ ] Алерты приходят в Telegram
  - [ ] Dashboard обновляется

### Критические метрики (срочно вмешаться!)
| Метрика | Норма | Критично |
|---------|-------|----------|
| Captcha success rate | ≥80% | <60% 🔴 |
| Bet success rate | ≥90% | <70% 🔴 |
| Avg bet delay | 3-15 мин | <1 мин 🔴 |
| Proxy uptime | 99% | <95% 🔴 |
| ROI | 1-5% | <0% или >30% 🔴 |

---

## 🛡️ БЕЗОПАСНОСТЬ

### Ежедневные проверки
- [ ] Прокси не светят реальный IP
- [ ] Сессии не истекают
- [ ] Балансы в норме (нет аномалий)
- [ ] Логи чистые

### Еженедельные проверки
- [ ] Ребалансировка банка выполнена
- [ ] Выводы прибыли сделаны
- [ ] Аккаунты не заблокированы
- [ ] API ключи действительны

### Ежемесячные проверки
- [ ] Пароли обновлены
- [ ] Прокси заменены (ротация)
- [ ] Резервные копии созданы
- [ ] Стратегия оптимизирована

---

## 🚨 АВАРИЙНЫЕ ПРОЦЕДУРЫ

### Если БК заблокировала аккаунт
1. Немедленно остановить инстанс: `docker stop vilki-scanner-X`
2. Проверить логи на предмет паттернов детекции
3. Сменить прокси и fingerprint
4. Создать новый аккаунт с другими данными

### Если капчи перестали решаться
1. Проверить баланс 2Captcha
2. Сменить сервис (на Anti-Captcha)
3. Обновить solver в коде
4. Временно снизить частоту ставок

### Если ROI упал ниже 0%
1. Проверить KellyConfig (возможно слишком агрессивно)
2. Уменьшить kelly_fraction до 0.15
3. Проверить актуальность вилок
4. Пересмотреть список БК

### Если прокси отвалился
1. Автоматическая пауза всех ставок
2. Активация резервного прокси
3. Проверка на утечку IP
4. Если IP засвечен — ротация аккаунтов

---

## 📈 ОПТИМИЗАЦИЯ (После недели работы)

### Настройка Kelly
```python
# Если win_rate > 70% — увеличить
kelly_fraction = 0.35  # Вместо 0.25

# Если win_rate < 50% — уменьшить
kelly_fraction = 0.15
```

### Настройка Anti-Pattern
```python
# Если аккаунты живут > 2 недель — активнее
max_bets_per_hour = 25  # Вместо 20

# Если баны — осторожнее
max_bets_per_hour = 10
active_hours = (10, 20)  # Уже диапазон
```

### Настройка прокси
- Заменить прокси с uptime < 95%
- Добавить больше Geo-локаций
- Купить выделенные IP (дороже, но надежнее)

---

## ✅ ФИНАЛЬНАЯ ПРОВЕРКА

Перед тем как нажать «ЗАПУСК»:

- [ ] Я прочитал весь чеклист
- [ ] Я протестировал на демо-счете
- [ ] У меня есть резервный план
- [ ] Я готов к возможным потерям
- [ ] Я понимаю риски

---

## 🎰 ЗАПУСК!

```bash
# Момент истины
echo "🚀 Запуск арбитражного завода..."
docker-compose up -d

# Наблюдение
docker-compose logs -f
streamlit run dashboard.py
```

---

**Удачи, бро! Помни: тише едешь — дальше будешь. 🍀**

*P.S. Не забудь вывести первую прибыль и отпраздновать! 🍾*
