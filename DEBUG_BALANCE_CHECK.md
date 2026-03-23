# 🔧 ОТЛАДКА ПРОВЕРКИ БАЛАНСА

## ❌ ОШИБКА: "Не найдены поля формы"

### ЧТО ПРОИЗОШЛО:
```
Селекторы не совпали с полями на сайте БК
```

### ПРИЧИНЫ:
```
1. БК изменила HTML структуру
2. Селекторы устарели
3. Страница не загрузилась полностью
4. Нужен JavaScript рендеринг
```

---

## 🔍 КАК ИСПРАВИТЬ:

### 1. Проверить скриншот:
```bash
# После ошибки будет создан скриншот
data/debug_login_error.png

# Открой и посмотри что на странице
```

### 2. Найти правильные селекторы:

**Открой браузер и страницу входа БК:**
```
https://www.marathonbet.ru/ru/login
```

**Нажми F12 (DevTools):**
```
1. Выбери инструмент (стрелочка)
2. Кликни на поле ввода логина
3. Посмотри HTML код
4. Найди name, id, class
```

**Пример:**
```html
<input name="username" id="username" type="text">
<!-- Селектор: input[name='username'] или #username -->

<input name="password" id="password" type="password">
<!-- Селектор: input[name='password'] или #password -->

<button type="submit" class="login-btn">Войти</button>
<!-- Селектор: button[type='submit'] или .login-btn -->
```

### 3. Обновить селекторы:

**В файле:** `backend/session_balance_checker.py`

```python
"marathon": {
    "login": "https://www.marathonbet.ru/ru/login",
    "balance": "https://www.marathonbet.ru/ru/mybets",
    "selectors": {
        "login": "input[name='username'], #username",  # ← Твои селекторы
        "password": "input[name='password'], #password",
        "submit": "button[type='submit'], .login-btn"
    }
}
```

---

## 🧪 ТЕСТИРОВАНИЕ СЕЛЕКТОРОВ:

### Тест 1: Проверка селекторов:
```python
# test_selectors.py
import asyncio
from playwright.async_api import async_playwright

async def test_selectors():
    playwright = await async_playwright().start()
    browser = await playwright.chromium.launch(headless=False)
    page = await browser.new_page()
    
    # Заходим на страницу входа
    await page.goto("https://www.marathonbet.ru/ru/login")
    
    # Пробуем селекторы
    selectors = {
        "login": "input[name='username'], #username",
        "password": "input[name='password'], #password",
        "submit": "button[type='submit'], .login-btn"
    }
    
    for name, selector in selectors.items():
        for sel in selector.split(", "):
            try:
                element = await page.query_selector(sel)
                if element:
                    print(f"✅ {name}: {sel}")
                    break
                else:
                    print(f"❌ {name}: {sel}")
            except Exception as e:
                print(f"❌ {name}: {sel} - {e}")
    
    await browser.close()

asyncio.run(test_selectors())
```

---

## 📊 ЧАСТЫЕ ПРОБЛЕМЫ:

### Проблема 1: БК использует динамические ID
```html
<input id="username_12345" ...>
```

**Решение:**
```python
# Использовать name или class
"login": "input[name='username'], .username-input"
```

### Проблема 2: JavaScript рендеринг
```
Поля появляются после загрузки JS
```

**Решение:**
```python
# Ждем появления элемента
await page.wait_for_selector("input[name='username']", timeout=5000)
```

### Проблема 3: iframe
```
Форма входа в iframe
```

**Решение:**
```python
# Переключаемся на iframe
frame = page.frame_locator("iframe[name='login']")
await frame.locator("input[name='username']").fill(login)
```

---

## 🎯 БЫСТРАЯ ОТЛАДКА:

### 1. Включить headless=False:
```python
# В session_balance_checker.py
self.browser = await self.playwright.chromium.launch(
    headless=False,  # ← Видимый браузер для отладки
    ...
)
```

### 2. Добавить паузы:
```python
# После page.goto()
await asyncio.sleep(3)  # Ждем загрузки
```

### 3. Логировать всё:
```python
logger.info(f"📄 Загружена страница: {page.url}")
logger.info(f"🔍 Поиск поля: {selector}")
logger.info(f"✅ Найдено: {element}")
```

---

## 📖 ПОЛЕЗНЫЕ ССЫЛКИ:

**Playwright Docs:**
```
https://playwright.dev/python/docs/selectors
```

**Selector Strategy:**
```
1. ID: #username
2. Name: input[name='username']
3. Class: .username-input
4. XPath: //input[@name='username']
```

---

## 🎯 ИТОГ:

**Если ошибка "Не найдены поля":**
```
1. Открой data/debug_login_error.png
2. Посмотри что на странице
3. Найди правильные селекторы через DevTools
4. Обнови в session_balance_checker.py
5. Протестируй
```

**БРО, ВСЁ ПОЛУЧИТСЯ!** 🚀

---

**GHOST IMPERIUM v1.0 - Debug Guide**

*© 2026 Ghost Imperium Team*
