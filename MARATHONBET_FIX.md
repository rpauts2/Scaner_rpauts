# 🔧 ОТЛАДКА АВТОРИЗАЦИИ MARATHONBET

## ❌ ПРОБЛЕМА:
```
Не найдены поля: login=None, password=None, submit=JSHandle@node
```

## ✅ ЧТО ИСПРАВЛЕНО:

### 1. Добавлены конкретные селекторы для Marathonbet:
```python
# Логин
"input[name='username']",
"input[id='username']",
"input[placeholder='Логин']",
"input[placeholder='Login']",

# Пароль
"input[name='password']",
"input[id='password']",
"input[placeholder='Пароль']",
"input[placeholder='Password']",

# Кнопка
"button[type='submit']",
"button:has-text('Войти')",
"button:has-text('Login')",
```

### 2. Добавлен XPath поиск:
```python
"//input[@type='text' and contains(@name, 'user')]",
"//input[@type='password']",
"//button[@type='submit']"
```

### 3. Увеличено время ожидания:
```python
await asyncio.sleep(3)  # Было 2 сек
```

---

## 🔍 КАК ПРОВЕРИТЬ ЧТО НА СТРАНИЦЕ:

### 1. Посмотри скриншот:
```
data/debug/marathon_login_page.png
```

### 2. Открой сам сайт:
```
https://www.marathonbet.ru/ru/login
```

### 3. Нажми F12 (DevTools):
```
1. Выбери инструмент (стрелочка)
2. Кликни на поле логина
3. Посмотри HTML
4. Найди name, id, class
```

---

## 🧪 ТЕСТОВЫЕ ДАННЫЕ:

**ВАЖНО:** Для теста нужны РЕАЛЬНЫЕ данные от БК!

```python
# test_account.py
TEST_ACCOUNT = {
    "account_id": "1 тест",
    "bookmaker": "marathon",
    "login": "ТВОЙ_РЕАЛЬНЫЙ_ЛОГИН",
    "password": "ТВОЙ_РЕАЛЬНЫЙ_ПАРОЛЬ"
}
```

---

## 📊 ЧТО ДЕЛАТЬ ЕСЛИ ВСЁ РАВНО НЕ РАБОТАЕТ:

### 1. Включи видимый браузер:
```python
# В auto_balance_checker.py
self.browser = await self.playwright.chromium.launch(
    headless=False,  # ← Видимый браузер!
    ...
)
```

### 2. Запусти тест:
```bash
python test_balance_full.py
```

### 3. Смотри что происходит:
```
Браузер откроется
Ты увидишь страницу входа
Система попытается найти поля
```

### 4. Посмотри скриншоты:
```
data/debug/marathon_login_page.png
data/debug/marathon_no_fields.png
```

---

## 🎯 АЛЬТЕРНАТИВА:

Если Marathonbet не работает - попробуй другую БК:

```python
# test_account.py
TEST_ACCOUNT = {
    "account_id": "1 тест",
    "bookmaker": "fonbet",  # ← Попробуй Fonbet
    "login": "ТВОЙ_ЛОГИН",
    "password": "ТВОЙ_ПАРОЛЬ"
}
```

---

## 📖 ПОЛЕЗНЫЕ ССЫЛКИ:

**Playwright Selectors:**
```
https://playwright.dev/python/docs/selectors
```

**XPath Guide:**
```
https://playwright.dev/python/docs/locators#xpath-locators
```

---

## 🎯 ИТОГ:

**ИСПРАВЛЕНО:**
```
✅ Конкретные селекторы для Marathonbet
✅ XPath поиск
✅ Увеличенное время ожидания
✅ Больше вариантов селекторов
```

**ОСТАЛОСЬ:**
```
⏳ Вписать реальные данные
⏳ Запустить тест
⏳ Посмотреть скриншоты
⏳ Проверить результат
```

---

**БРО, ПРОБУЙ ЕЩЁ РАЗ!** 🚀

**ЕСЛИ НЕ ПОЛУЧИТСЯ - СМОТРИ СКРИНШОТЫ В data/debug/** 📸

---

**GHOST IMPERIUM v1.0 - Marathonbet Fix**

*© 2026 Ghost Imperium Team*
