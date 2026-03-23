# 📅 ДЕНЬ 1: РЕАЛЬНЫЙ БАЛАНС С БК

## ✅ ЗАДАЧИ НА СЕГОДНЯ:

### 1. Интеграция Bookmaker Balance Checker
### 2. Тестирование на реальных аккаунтах
### 3. Обработка ошибок
### 4. Документация

---

## 🔧 ЧТО УЖЕ СОЗДАНО:

**Файл:** `backend/bookmaker_balance.py`

**Функционал:**
```python
✅ Playwright автоматизация
✅ Селекторы для 5 БК
✅ Парсинг баланса
✅ Проверка всех аккаунтов
```

---

## 🚀 ИНТЕГРАЦИЯ В DESKTOP APP:

### ШАГ 1: Импорт модуля

```python
# В начале desktop_app.py
from backend.bookmaker_balance import BookmakerBalanceChecker
import asyncio
```

### ШАГ 2: Инициализация

```python
# В __init__ метода MainWindow
self.balance_checker = BookmakerBalanceChecker()
```

### ШАГ 3: Асинхронный вызов

```python
async def check_real_balances(self):
    """Проверка реальных балансов"""
    await self.balance_checker.initialize()
    
    balances = await self.balance_checker.check_all_balances(
        self.data_cache['accounts']
    )
    
    # Обновляем балансы в аккаунтах
    for account in self.data_cache['accounts']:
        account_id = account.get('account_id')
        if account_id in balances:
            account['balance'] = balances[account_id]
    
    # Обновляем таблицу
    self.populate_accounts_table()
    
    await self.balance_checker.close()
```

---

## 🎯 ТЕСТИРОВАНИЕ:

### Тест 1: Проверка селекторов
```bash
python -c "
from backend.bookmaker_balance import BookmakerBalanceChecker
import asyncio

async def test():
    checker = BookmakerBalanceChecker()
    await checker.initialize()
    
    # Тест на одном аккаунте
    balance = await checker.check_balance(
        bookmaker='marathon',
        login='TEST_LOGIN',
        password='TEST_PASSWORD'
    )
    
    print(f'Баланс: {balance}₽')
    await checker.close()

asyncio.run(test())
"
```

### Тест 2: Интеграция с UI
```
1. Запустить Desktop App
2. Добавить аккаунт
3. Нажать "Авторизоваться"
4. Проверить баланс в таблице
```

---

## 🐛 ОБРАБОТКА ОШИБОК:

### Ошибка 1: Неправильный логин/пароль
```python
try:
    balance = await checker.check_balance(...)
except LoginError:
    print("❌ Неверный логин или пароль")
    account['balance'] = 0
    account['status'] = 'login_error'
```

### Ошибка 2: БК недоступен
```python
except NetworkError:
    print("❌ БК недоступен")
    account['balance'] = 0
    account['status'] = 'network_error'
```

### Ошибка 3: Баланс не найден
```python
if balance is None:
    print("⚠️ Баланс не найден")
    account['balance'] = 0
    account['status'] = 'balance_not_found'
```

---

## 📊 РЕЗУЛЬТАТ ДНЯ 1:

**Ожидаемый результат:**
```
✅ Баланс берется РЕАЛЬНЫЙ с сайта БК
✅ Обновляется при авторизации
✅ Обрабатываются ошибки
✅ Показывается в таблице
```

**Статус в таблице:**
```
🟢 Активен (баланс > 0)
🔴 Ошибка входа (неверный логин/пароль)
🟡 БК недоступен (сетевая ошибка)
⚪ Баланс не найден (проблема с селектором)
```

---

## 📖 СЛЕДУЮЩИЕ ШАГИ:

**День 2:** LIVE Вилки  
**День 3:** Авто-ставки  
**День 4:** Telegram бот  
**День 5:** Прокси + Anti-Detect  
**День 6:** Тестирование  
**День 7:** Production запуск  

---

**БРО, НАЧИНАЕМ ИНТЕГРАЦИЮ!** 🚀

**GHOST IMPERIUM v1.0 - День 1**

*© 2026 Ghost Imperium Team*
