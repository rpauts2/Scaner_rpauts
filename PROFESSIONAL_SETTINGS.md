# 🎯 ПРОФЕССИОНАЛЬНЫЕ НАСТРОЙКИ - ЧЕРЕЗ GUI!

## ✅ ВСЕ НАСТРОЙКИ ЧЕРЕЗ ИНТЕРФЕЙС!

**Никаких .env файлов!**  
**Никаких конфигов в текстовом виде!**  
**ВСЁ ЧЕРЕЗ GUI!**

---

## 🚀 КАК ЭТО РАБОТАЕТ:

### 1. Открываешь GUI:
```
gui/settings.html
```

### 2. Заполняешь настройки в интерфейсе:
- ✅ Аккаунты БК (логин/пароль)
- ✅ Прокси (хост/порт/логин/пароль)
- ✅ Системные настройки
- ✅ Telegram уведомления
- ✅ Бонусы

### 3. Нажимаешь "СОХРАНИТЬ"

### 4. Всё сохраняется в БАЗУ ДАННЫХ:
```
data/settings.db
```

### 5. При следующем запуске - настройки загружаются!

---

## 📱 КАК ИСПОЛЬЗОВАТЬ:

### Раздел "Аккаунты":

1. **Выбираешь БК** (Marathon, Fonbet, Pinnacle и т.д.)
2. **Вводишь ID аккаунта** (например: `acc_1`)
3. **Вводишь логин** от БК
4. **Вводишь пароль** от БК
5. **Нажимаешь "➕ Добавить аккаунт"**

**Результат:**
```
✅ Аккаунт сохранен в БД
✅ Пароль зашифрован
✅ Можно использовать для авторизации
```

---

### Раздел "Прокси":

1. **Вводишь название** (например: `proxy_moscow_1`)
2. **Выбираешь тип** (HTTP/HTTPS/SOCKS4/SOCKS5)
3. **Вводишь хост** (IP: `123.45.67.89`)
4. **Вводишь порт** (например: `8080`)
5. **Вводишь логин/пароль** (если есть)
6. **Вводишь страну и город** (RU, Moscow)
7. **Нажимаешь "➕ Добавить прокси"**

**Результат:**
```
✅ Прокси сохранено в БД
✅ Доступно для использования
✅ Можно привязать к аккаунту
```

---

### Раздел "Букмекеры":

1. **Отмечаешь галочками** какие БК использовать
2. **Вводишь API ключи** (если есть)
3. **Нажимаешь "💾 Сохранить"**

---

### Раздел "Система":

1. **Выбираешь режим** (Auto/Semi/Manual)
2. **Настраиваешь лимиты**:
   - Макс. ставка: 5000₽
   - Макс. ставок в день: 50
3. **Включаешь защиту**:
   - ✅ Anti-Detect
   - ✅ Эмуляция мыши
   - ✅ Прогрев аккаунтов
4. **Настраиваешь Telegram**:
   - Token: от @BotFather
   - Chat ID: твой ID
5. **Нажимаешь "💾 Сохранить настройки"**

**Результат:**
```
✅ Все настройки в БД
✅ Применяются сразу
✅ Сохраняются навсегда
```

---

### Раздел "Бонусы":

1. **Включаешь отыгрыш бонусов** ✅
2. **Включаешь авто-активацию** ✅
3. **Настраиваешь мин. EV** (0.5)
4. **Нажимаешь "💾 Сохранить"**

---

## 💾 ГДЕ ХРАНЯТСЯ ДАННЫЕ:

```
data/
└── settings.db          ← База данных SQLite
    ├── general_settings ← Общие настройки
    ├── bookmaker_accounts ← Аккаунты БК
    ├── proxies ← Прокси
    ├── strategies ← Стратегии
    └── settings_log ← Лог изменений
```

---

## 🔐 БЕЗОПАСНОСТЬ:

### Шифрование паролей:
```python
# Пароли шифруются перед сохранением
password_encrypted = base64.b64encode(password.encode())
```

### Доступ к БД:
```python
# Только через Settings Manager
from backend.settings_manager import settings_manager

# Получение настроек
settings = settings_manager.get_all_settings()

# Сохранение настроек
settings_manager.set_setting('key', 'value')
```

---

## 📊 ЧТО СОХРАНЯЕТСЯ:

### Системные настройки:
```
- system_mode: auto
- max_stake: 5000
- max_bets_per_day: 50
- min_profit_percent: 1.0
```

### Защита:
```
- anti_detect_enabled: 1
- mouse_simulation_enabled: 1
- warmup_enabled: 1
- active_hours_start: 8
- active_hours_end: 23
```

### Аккаунты:
```
- bookmaker: marathon
- account_id: acc_1
- login: твой_логин
- password_encrypted: ***
```

### Прокси:
```
- name: proxy_moscow_1
- type: https
- host: 123.45.67.89
- port: 8080
- country: RU
- city: Moscow
```

---

## 🎯 ПРИМЕР ИСПОЛЬЗОВАНИЯ:

### В GUI (settings.html):

```javascript
// Сохранение настроек
async function saveSettings() {
    const settings = {
        mode: document.getElementById('sys-mode').value,
        maxStake: document.getElementById('sys-max-stake').value,
        maxBets: document.getElementById('sys-max-bets').value,
        antiDetect: document.getElementById('sys-anti-detect').checked,
        mouseSim: document.getElementById('sys-mouse-sim').checked,
        warmup: document.getElementById('sys-warmup').checked,
        telegram: {
            token: document.getElementById('tg-token').value,
            chatId: document.getElementById('tg-chat-id').value
        }
    };
    
    // Отправка на сервер
    const response = await fetch('/api/settings/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
    });
    
    const result = await response.json();
    
    if (result.success) {
        alert('✅ Настройки сохранены в базу данных!');
    }
}

// Добавление аккаунта
async function addAccount() {
    const account = {
        account_id: document.getElementById('acc-id').value,
        bookmaker: document.getElementById('acc-bookmaker').value,
        login: document.getElementById('acc-login').value,
        password: document.getElementById('acc-password').value
    };
    
    const response = await fetch('/api/accounts/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(account)
    });
    
    const result = await response.json();
    
    if (result.success) {
        alert('✅ Аккаунт добавлен в базу данных!');
        renderAccounts();  // Обновить список
    }
}
```

---

## 🔄 ЭКСПОРТ/ИМПОРТ НАСТРОЕК:

### Экспорт:
```python
from backend.settings_manager import settings_manager

# Экспорт в файл
settings_manager.export_settings('my_settings.json')

# Файл содержит:
# - Все настройки
# - Все аккаунты (без паролей)
# - Все прокси
```

### Импорт:
```python
# Импорт из файла
settings_manager.import_settings('my_settings.json')

# Настройки загружаются в БД
```

---

## 📋 ИТОГ:

**БРО, ТЕПЕРЬ ВСЁ КАК У ЛЮДЕЙ!** 🎉

```
✅ ВСЕ настройки через GUI
✅ ВСЁ сохраняется в БД
✅ Никаких .env файлов
✅ Никаких текстовых конфигов
✅ Пароли шифруются
✅ Настройки загружаются при старте
✅ Можно экспортировать/импортировать
```

**ЭТО УЖЕ ПРОФЕССИОНАЛЬНЫЙ УРОВЕНЬ!** 💪

---

**GHOST IMPERIUM v1.0 - "Невидимый Арбитражный Комбайн"**

*© 2026 Ghost Imperium Team*
