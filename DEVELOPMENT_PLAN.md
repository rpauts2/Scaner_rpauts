# 🎯 GHOST IMPERIUM v1.0 — ПЛАН РАЗРАБОТКИ
## От прототипа до профессионального продукта

---

## 📊 ТЕКУЩАЯ ГОТОВНОСТЬ

```
╔═══════════════════════════════════════════════════════════╗
║  КОМПОНЕНТ              │ ГОТОВНОСТЬ │ СТАТУС             ║
╠═══════════════════════════════════════════════════════════╣
║  Backend (Ядро)         │    95%     │ ✅ Почти готово    ║
║  Защита (Anti-Fraud)    │    90%     │ ✅ Хорошо          ║
║  Банкролл менеджмент    │    85%     │ ✅ Работает        ║
║  Бонусы (Bonus Hunter)  │    80%     │ ✅ Функционально   ║
║  GUI (Интерфейс)        │    70%     │ ⚠️ Нужна интеграция║
║  API Server             │    40%     │ ❌ Критично        ║
║  База данных            │    50%     │ ❌ Требует работы  ║
║  Telegram Bot           │    50%     │ ❌ Требует работы  ║
║  EXE Упаковка           │     0%     │ ❌ Не начато       ║
╠═══════════════════════════════════════════════════════════╣
║  ОБЩАЯ ГОТОВНОСТЬ       │    75%     │ ⚠️ Нужна доработка ║
╚═══════════════════════════════════════════════════════════╝
```

---

## 🗓️ ДЕТАЛЬНЫЙ ПЛАН (10 ДНЕЙ)

---

## 📅 ДЕНЬ 1: API SERVER (Критично)

### Задача:
Создать Flask/FastAPI сервер для связи GUI ↔ Backend

### Файлы:
```
backend/
├── api_server.py          ← Главный сервер
├── api/
│   ├── __init__.py
│   ├── routes.py          ← API маршруты
│   ├── websocket.py       ← WebSocket для real-time
│   └── auth.py            ← Авторизация
└── database/
    ├── __init__.py
    ├── models.py          ← SQLite модели
    └── repository.py      ← Доступ к данным
```

### Код (api_server.py):
```python
"""
GHOST IMPERIUM API Server
Flask server for GUI ↔ Backend communication
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import json

app = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Глобальные объекты
from backend.main_controller import GhostImperiumController
from backend.storage.database import db

controller = None

# ========== API ROUTES ==========

@app.route('/api/status', methods=['GET'])
def get_status():
    """Получить статус системы"""
    if controller:
        stats = controller.get_stats()
        return jsonify({
            'success': True,
            'status': 'running' if controller.running else 'stopped',
            'stats': stats
        })
    return jsonify({'success': True, 'status': 'idle'})

@app.route('/api/start', methods=['POST'])
def start_system():
    """Запуск системы"""
    if controller:
        threading.Thread(target=controller.run, daemon=True).start()
        socketio.emit('system_started', {'status': 'running'})
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Controller not initialized'})

@app.route('/api/stop', methods=['POST'])
def stop_system():
    """Остановка системы"""
    if controller:
        controller.stop()
        socketio.emit('system_stopped', {'status': 'stopped'})
        return jsonify({'success': True})
    return jsonify({'success': False})

@app.route('/api/accounts', methods=['GET', 'POST'])
def accounts():
    """Управление аккаунтами"""
    if request.method == 'GET':
        # Получить все аккаунты
        accounts_data = db.get_all_accounts() if db else []
        return jsonify({'success': True, 'accounts': accounts_data})
    
    elif request.method == 'POST':
        # Добавить аккаунт
        data = request.json
        if db:
            db.add_account(data)
            socketio.emit('account_added', data)
            return jsonify({'success': True})
        return jsonify({'success': False, 'error': 'Database not available'})

@app.route('/api/proxies', methods=['GET', 'POST'])
def proxies():
    """Управление прокси"""
    if request.method == 'GET':
        proxies_data = db.get_all_proxies() if db else []
        return jsonify({'success': True, 'proxies': proxies_data})
    
    elif request.method == 'POST':
        data = request.json
        if db:
            db.add_proxy(data)
            socketio.emit('proxy_added', data)
            return jsonify({'success': True})
        return jsonify({'success': False})

@app.route('/api/forks', methods=['GET'])
def get_forks():
    """Получить последние вилки"""
    forks = []
    if controller:
        forks = controller.get_recent_forks(limit=50)
    return jsonify({'success': True, 'forks': forks})

@app.route('/api/settings', methods=['GET', 'PUT'])
def settings():
    """Настройки системы"""
    if request.method == 'GET':
        # Загрузка из config/settings.yaml
        import yaml
        try:
            with open('config/settings.yaml', 'r') as f:
                settings = yaml.safe_load(f)
            return jsonify({'success': True, 'settings': settings})
        except:
            return jsonify({'success': False, 'error': 'Config not found'})
    
    elif request.method == 'PUT':
        # Сохранение в config/settings.yaml
        import yaml
        data = request.json
        with open('config/settings.yaml', 'w') as f:
            yaml.dump(data, f)
        socketio.emit('settings_updated', data)
        return jsonify({'success': True})

# ========== WEBSOCKET EVENTS ==========

@socketio.on('connect')
def handle_connect():
    """Клиент подключился"""
    print('Client connected')
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Клиент отключился"""
    print('Client disconnected')

def broadcast_fork(fork_data):
    """Трансляция новой вилки всем клиентам"""
    socketio.emit('new_fork', fork_data)

def broadcast_log(log_entry):
    """Трансляция лога всем клиентам"""
    socketio.emit('new_log', log_entry)

# ========== ЗАПУСК СЕРВЕРА ==========

def run_server(host='0.0.0.0', port=5000):
    """Запуск API сервера"""
    socketio.run(app, host=host, port=port, debug=False)

if __name__ == '__main__':
    run_server()
```

### Зависимости (requirements.txt):
```bash
flask==3.0.0
flask-cors==4.0.0
flask-socketio==5.3.0
python-socketio==5.10.0
eventlet==0.34.2
```

### Результат дня:
✅ API Server работает на порту 5000  
✅ GUI может отправлять/получать данные  
✅ WebSocket для real-time обновлений  

---

## 📅 ДЕНЬ 2: БАЗА ДАННЫХ (SQLite)

### Задача:
Создать полноценную базу данных для хранения всех настроек

### Файлы:
```
backend/
└── database/
    ├── __init__.py
    ├── models.py          ← Модели таблиц
    ├── repository.py      ← Репозиторий
    └── migrations.py      ← Миграции
```

### Код (models.py):
```python
"""
SQLite Database Models
"""
import sqlite3
from datetime import datetime
import json

DATABASE_PATH = 'data/ghost_imperium.db'

def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Инициализация базы данных"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Таблица аккаунтов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT UNIQUE,
            bookmaker TEXT,
            login TEXT,
            password_encrypted TEXT,
            proxy_id INTEGER,
            active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (proxy_id) REFERENCES proxies(id)
        )
    ''')
    
    # Таблица прокси
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS proxies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            proxy_type TEXT,
            host TEXT,
            port INTEGER,
            username TEXT,
            password_encrypted TEXT,
            country TEXT,
            city TEXT,
            active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица ставок
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT,
            bookmaker TEXT,
            event_id TEXT,
            market TEXT,
            selection TEXT,
            odds REAL,
            stake REAL,
            profit REAL,
            status TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица настроек
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица бонусов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bonuses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT,
            bookmaker TEXT,
            bonus_type TEXT,
            amount REAL,
            wagering REAL,
            progress REAL DEFAULT 0,
            status TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# ========== РЕПОЗИТОРИЙ ==========

class AccountRepository:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM accounts')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    @staticmethod
    def add(account_data):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO accounts (account_id, bookmaker, login, password_encrypted, proxy_id, active)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            account_data['account_id'],
            account_data['bookmaker'],
            account_data['login'],
            account_data['password'],  # Тут нужно шифрование
            account_data.get('proxy_id'),
            account_data.get('active', 1)
        ))
        conn.commit()
        conn.close()
        return True
    
    @staticmethod
    def delete(account_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM accounts WHERE account_id = ?', (account_id,))
        conn.commit()
        conn.close()

class ProxyRepository:
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM proxies')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    @staticmethod
    def add(proxy_data):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO proxies (name, proxy_type, host, port, username, password_encrypted, country, city, active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            proxy_data['name'],
            proxy_data['type'],
            proxy_data['host'],
            proxy_data['port'],
            proxy_data.get('username'),
            proxy_data.get('password'),
            proxy_data.get('country'),
            proxy_data.get('city'),
            proxy_data.get('active', 1)
        ))
        conn.commit()
        conn.close()
        return True

# Инициализация при импорте
init_db()
```

### Результат дня:
✅ База данных создана  
✅ Все таблицы инициализированы  
✅ Репозиторий для CRUD операций  

---

## 📅 ДЕНЬ 3: GUI INTEGRATION

### Задача:
Связать GUI с Backend через API

### Файлы:
```
gui/
├── app.html              ← Обновить
├── settings.html         ← Обновить
└── js/
    └── api_client.js     ← Новый файл
```

### Код (api_client.js):
```javascript
/**
 * API Client for GUI ↔ Backend communication
 */

const API_BASE_URL = 'http://localhost:5000/api';
const SOCKET_URL = 'http://localhost:5000';

class GhostAPI {
    constructor() {
        this.socket = null;
        this.listeners = {};
    }

    // ========== HTTP REQUESTS ==========

    async get(endpoint) {
        const response = await fetch(`${API_BASE_URL}${endpoint}`);
        return await response.json();
    }

    async post(endpoint, data) {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    }

    async put(endpoint, data) {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        return await response.json();
    }

    // ========== SYSTEM CONTROL ==========

    async getStatus() {
        return await this.get('/status');
    }

    async startSystem() {
        return await this.post('/start');
    }

    async stopSystem() {
        return await this.post('/stop');
    }

    // ========== ACCOUNTS ==========

    async getAccounts() {
        return await this.get('/accounts');
    }

    async addAccount(account) {
        return await this.post('/accounts', account);
    }

    async deleteAccount(accountId) {
        return await this.post('/accounts/delete', { account_id: accountId });
    }

    // ========== PROXIES ==========

    async getProxies() {
        return await this.get('/proxies');
    }

    async addProxy(proxy) {
        return await this.post('/proxies', proxy);
    }

    // ========== FORKS ==========

    async getForks() {
        return await this.get('/forks');
    }

    // ========== SETTINGS ==========

    async getSettings() {
        return await this.get('/settings');
    }

    async saveSettings(settings) {
        return await this.put('/settings', settings);
    }

    // ========== WEBSOCKET ==========

    connectSocket() {
        this.socket = io(SOCKET_URL);

        this.socket.on('connect', () => {
            console.log('Connected to API server');
            this.emit('connected');
        });

        this.socket.on('new_fork', (data) => {
            this.emit('fork', data);
        });

        this.socket.on('new_log', (data) => {
            this.emit('log', data);
        });

        this.socket.on('system_started', (data) => {
            this.emit('system_started', data);
        });

        this.socket.on('system_stopped', (data) => {
            this.emit('system_stopped', data);
        });
    }

    on(event, callback) {
        if (!this.listeners[event]) {
            this.listeners[event] = [];
        }
        this.listeners[event].push(callback);
    }

    emit(event, data) {
        if (this.listeners[event]) {
            this.listeners[event].forEach(callback => callback(data));
        }
    }
}

// Глобальный экземпляр
const api = new GhostAPI();
```

### Обновление app.html:
```javascript
// Заменить симуляцию на реальные данные:

// При загрузке
window.onload = async function() {
    api.connectSocket();
    
    // Загрузка статус
    const status = await api.getStatus();
    updateStatus(status);
    
    // Загрузка вилок
    const forks = await api.getForks();
    renderForks(forks);
    
    // Подписка на обновления
    api.on('fork', (data) => {
        addFork(data);
    });
    
    api.on('log', (data) => {
        addLog(data.message, data.type);
    });
};

// Кнопка запуска
function startSystem() {
    api.startSystem().then(response => {
        if (response.success) {
            addLog('Система запущена', 'info');
        }
    });
}
```

### Результат дня:
✅ GUI получает реальные данные  
✅ Кнопки работают через API  
✅ Real-time обновления через WebSocket  

---

## 📅 ДЕНЬ 4-5: TELEGRAM BOT

### Задача:
Полная интеграция Telegram бота

### Файлы:
```
backend/
└── telegram/
    ├── __init__.py
    ├── bot.py            ← Главный бот
    ├── handlers.py       ← Обработчики команд
    └── messages.py       ← Шаблоны сообщений
```

### Результат:
✅ Бот отвечает на /start, /status, /forks  
✅ Уведомления о вилках  
✅ Уведомления о ставках  
✅ Кнопки подтверждения  

---

## 📅 ДЕНЬ 6-7: ТЕСТИРОВАНИЕ

### Задача:
Протестировать все компоненты

### Чеклист:
```
□ API Server запускается
□ База данных сохраняет данные
□ GUI отображает реальные данные
□ Аккаунты добавляются/удаляются
□ Прокси добавляются/удаляются
□ Настройки сохраняются
□ Telegram бот отвечает
□ Вилки находятся
□ Ставки размещаются
```

---

## 📅 ДЕНЬ 8-10: EXE УПАКОВКА

### Задача:
Создать standalone EXE файл

### Инструменты:
```bash
pip install pyinstaller
pip install cx_Freeze
```

### Файл спецификации (ghost.spec):
```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['start.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config/', 'config'),
        ('gui/', 'gui'),
        ('data/', 'data'),
    ],
    hiddenimports=[
        'flask',
        'flask_cors',
        'flask_socketio',
        'playwright',
        'pydantic',
        'yaml',
        'sqlite3',
    ],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='GHOST_IMPERIUM',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # True для отладки
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='gui/icon.ico',  # Иконка
)
```

### Команда сборки:
```bash
# Windows
pyinstaller --clean ghost.spec

# Результат будет в dist/GHOST_IMPERIUM.exe
```

### Результат:
✅ Один EXE файл  
✅ Все зависимости внутри  
✅ Работает без Python  
✅ Автозапуск при старте  

---

## 📦 ФИНАЛЬНАЯ СТРУКТУРА ПРОДУКТА:

```
GHOST_IMPERIUM_v1.0/
├── 📄 GHOST_IMPERIUM.exe    ← Главный файл
├── 📁 config/
│   └── settings.yaml
├── 📁 data/
│   ├── database.db
│   ├── logs/
│   └── sessions/
├── 📄 README.pdf            ← Инструкция
└── 📄 LICENSE.txt
```

---

## 🎯 ИТОГОВЫЙ ТАЙМЛАЙН:

```
╔═══════════════════════════════════════════════════════════╗
║  ДЕНЬ  │  ЗАДАЧА              │  СТАТУС    │  ЧАСЫ       ║
╠═══════════════════════════════════════════════════════════╣
║   1    │  API Server          │  [ ]       │  8-10       ║
║   2    │  База данных         │  [ ]       │  6-8        ║
║   3    │  GUI Integration     │  [ ]       │  8-10       ║
║   4    │  Telegram Bot (1)    │  [ ]       │  6-8        ║
║   5    │  Telegram Bot (2)    │  [ ]       │  6-8        ║
║   6    │  Тестирование (1)    │  [ ]       │  8-10       ║
║   7    │  Тестирование (2)    │  [ ]       │  8-10       ║
║   8    │  EXE Упаковка (1)    │  [ ]       │  6-8        ║
║   9    │  EXE Упаковка (2)    │  [ ]       │  6-8        ║
║  10    │  Финальные тесты     │  [ ]       │  8-10       ║
╠═══════════════════════════════════════════════════════════╣
║  ИТОГО: 10 дней | 70-90 часов работы                     ║
╚═══════════════════════════════════════════════════════════╝
```

---

## 💡 ОПТИМИЗАЦИЯ (если нужно быстрее):

### Минимальная версия (5 дней):
```
День 1: API Server
День 2: База данных + GUI Integration
День 3: Тестирование
День 4: EXE Упаковка
День 5: Финальные тесты
```

### Максимальная версия (15 дней):
```
+ Графики и статистика
+ Мультиязычность
+ Автообновления
+ Облачная синхронизация
+ Мобильное приложение
```

---

## 🚀 СЛЕДУЮЩИЕ ШАГИ:

1. **Выбери темп** (5, 10, или 15 дней)
2. **Начни с Дня 1** (API Server)
3. **Тестируй каждый день**
4. **Финализируй EXE**

---

**Бро, это ПОЛНЫЙ ПЛАН от А до Я!** 🎯

*Хочешь чтобы я начал реализацию с Дня 1?* 🚀

*Или хочешь сначала что-то обсудить/изменить?* 🤔

---

**GHOST IMPERIUM v1.0 — "Невидимый Арбитражный Комбайн"**

*© 2026 Ghost Imperium Team*
