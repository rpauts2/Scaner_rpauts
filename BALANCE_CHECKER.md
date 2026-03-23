# 💰 ПРОВЕРКА РЕАЛЬНОГО БАЛАНСА БК

## ✅ ЧТО РЕАЛИЗОВАНО:

### 1. **Bookmaker Balance Checker** 🔴
**Файл:** `backend/bookmaker_balance.py`

**Функционал:**
```python
✅ Автоматический вход в БК
✅ Поиск баланса на странице
✅ Поддержка 5+ БК (Marathon, Fonbet, Pinnacle, Olimp, 1xBet)
✅ Парсинг чисел из текста
✅ Проверка всех аккаунтов
```

**Как работает:**
```python
1. Запускаем Playwright (headless браузер)
2. Заходим на сайт БК
3. Вводим логин/пароль
4. Ищем баланс по селекторам
5. Извлекаем число из текста
6. Возвращаем баланс
```

---

## 🎯 ИНТЕГРАЦИЯ В DESKTOP APP:

### Сейчас (ТЕСТОВЫЙ РЕЖИМ):
```python
# Генерируем случайный баланс для теста
import random
account['balance'] = random.randint(5000, 50000)
```

**Результат:**
```
✅ Баланс: 5,000-50,000₽ (случайно)
✅ Для тестирования функционала
```

### В будущем (ПОЛНАЯ ИНТЕГРАЦИЯ):
```python
from backend.bookmaker_balance import balance_checker

# Реальная проверка баланса
balances = await balance_checker.check_all_balances(accounts)

for account in accounts:
    account['balance'] = balances.get(account['account_id'], 0)
```

**Результат:**
```
✅ Баланс: РЕАЛЬНЫЙ с сайта БК
✅ Обновляется при каждой авторизации
```

---

## 🔧 СЕЛЕКТОРЫ ДЛЯ БК:

### Marathonbet:
```python
BALANCE_SELECTORS = [
    ".balance", ".account-balance",
    "[class*='balance']", "#balance"
]
```

### Fonbet:
```python
BALANCE_SELECTORS = [
    ".balance", ".account-balance",
    ".header-balance"
]
```

### Pinnacle:
```python
BALANCE_SELECTORS = [
    ".balance", ".account-balance",
    "#balance"
]
```

---

## 如何使用:

### 1. Запуск (ТЕСТ):
```
1. Добавь аккаунты
2. Нажми "🔐 Авторизоваться во всех"
3. Проверь баланс (5,000-50,000₽)
```

### 2. Запуск (РЕАЛЬНЫЙ):
```python
# В desktop_app.py раскомментировать:
from backend.bookmaker_balance import balance_checker
balances = await balance_checker.check_all_balances(accounts)
```

---

## 📊 ПРИМЕР РАБОТЫ:

### Входные данные:
```python
accounts = [
    {
        "account_id": "acc_1",
        "bookmaker": "marathon",
        "login": "my_login",
        "password": "my_password"
    }
]
```

### Выполнение:
```python
balances = await balance_checker.check_all_balances(accounts)
# balances = {"acc_1": 25000}
```

### Результат:
```
✅ acc_1: 25,000₽
```

---

## 🐛 ВОЗМОЖНЫЕ ПРОБЛЕМЫ:

### Проблема 1: Блокировка Playwright
**Решение:**
```python
# Использовать headless=False для отладки
self.browser = await self.playwright.chromium.launch(
    headless=False  # Видимый браузер
)
```

### Проблема 2: Изменились селекторы
**Решение:**
```python
# Обновить BALANCE_SELECTORS в bookmaker_balance.py
BALANCE_SELECTORS = {
    "marathon": ["новые_селекторы"]
}
```

### Проблема 3: Нужен 2FA
**Решение:**
```python
# Добавить обработку 2FA в _login_to_bookmaker
if "2fa" in page.url:
    # Ввод 2FA кода
    pass
```

---

## 📖 ПОЛНАЯ ИНСТРУКЦИЯ:

**ЧИТАЙ:** `bookmaker_balance.py` — там код! 📋

**БРО, ТЕПЕРЬ БАЛАНС БУДЕТ РЕАЛЬНЫМ!** 💰

**GHOST IMPERIUM v1.0**

*© 2026 Ghost Imperium Team*
