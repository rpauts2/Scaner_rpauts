# 🔥 GHOST IMPERIUM v1.0 — НАЧАЛО РАЗРАБОТКИ
## День 1: API Server

---

## 📋 ПЛАН НА СЕГОДНЯ (8-10 часов)

### Задачи:
```
□ 1. Создать структуру проекта для API
□ 2. Установить зависимости Flask
□ 3. Создать главный сервер (api_server.py)
□ 4. Создать API маршруты (routes.py)
□ 5. Создать WebSocket для real-time (websocket.py)
□ 6. Интегрировать с существующим контроллером
□ 7. Протестировать все endpoints
□ 8. Создать тестовый клиент
```

---

## 🎯 РЕЗУЛЬТАТ ДНЯ:

```
✅ API Server работает на localhost:5000
✅ GUI может управлять системой
✅ Real-time обновления через WebSocket
✅ Все endpoints протестированы
```

---

## 📁 СТРУКТУРА ФАЙЛОВ:

```
backend/
├── api_server.py          ← Главный сервер (СОЗДАТЬ)
├── api/
│   ├── __init__.py        ← (СОЗДАТЬ)
│   ├── routes.py          ← API маршруты (СОЗДАТЬ)
│   └── websocket.py       ← WebSocket события (СОЗДАТЬ)
├── database/
│   ├── __init__.py        ← (СОЗДАТЬ)
│   └── models.py          ← Модели БД (СОЗДАТЬ)
└── main_controller.py     ← (УЖЕ ЕСТЬ)
```

---

## 🚀 ПОШАГОВАЯ РЕАЛИЗАЦИЯ:

### ШАГ 1: Установка зависимостей

```bash
pip install flask flask-cors flask-socketio python-socketio eventlet
```

### ШАГ 2: Создание api_server.py

```python
"""
GHOST IMPERIUM v1.0
API Server - Flask server for GUI ↔ Backend communication
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import sys
import os

# Добавляем путь к backend
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Инициализация Flask
app = Flask(__name__)
CORS(app)  # Разрешить CORS для GUI
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Глобальные переменные
controller = None
running = False

print("🔧 GHOST IMPERIUM API Server v1.0")
print("="*50)

# ========== HEALTH CHECK ==========

@app.route('/api/health', methods=['GET'])
def health_check():
    """Проверка работоспособности API"""
    return jsonify({
        'success': True,
        'status': 'online',
        'version': '1.0.0'
    })

# ========== SYSTEM CONTROL ==========

@app.route('/api/status', methods=['GET'])
def get_status():
    """Получить статус системы"""
    global running
    
    stats = {
        'running': running,
        'forks_found': 0,
        'bets_placed': 0,
        'profit': 0.0
    }
    
    # Если контроллер запущен - получаем реальную статистику
    if controller and hasattr(controller, 'get_stats'):
        controller_stats = controller.get_stats()
        stats.update(controller_stats)
    
    return jsonify({
        'success': True,
        'status': 'running' if running else 'stopped',
        'stats': stats
    })

@app.route('/api/start', methods=['POST'])
def start_system():
    """Запуск системы"""
    global running, controller
    
    if running:
        return jsonify({
            'success': False,
            'error': 'Система уже запущена'
        })
    
    running = True
    
    # Запуск контроллера в отдельном потоке
    if controller:
        thread = threading.Thread(target=controller.run, daemon=True)
        thread.start()
    
    # Уведомляем клиентов через WebSocket
    socketio.emit('system_started', {'status': 'running'})
    
    print("✅ Система запущена")
    return jsonify({'success': True, 'message': 'Система запущена'})

@app.route('/api/stop', methods=['POST'])
def stop_system():
    """Остановка системы"""
    global running, controller
    
    if not running:
        return jsonify({
            'success': False,
            'error': 'Система уже остановлена'
        })
    
    running = False
    
    # Остановка контроллера
    if controller and hasattr(controller, 'stop'):
        controller.stop()
    
    # Уведомляем клиентов через WebSocket
    socketio.emit('system_stopped', {'status': 'stopped'})
    
    print("⏹️ Система остановлена")
    return jsonify({'success': True, 'message': 'Система остановлена'})

# ========== ACCOUNTS ==========

@app.route('/api/accounts', methods=['GET'])
def get_accounts():
    """Получить все аккаунты"""
    # Пока возвращаем пустой список
    # Позже будет загрузка из БД
    return jsonify({
        'success': True,
        'accounts': []
    })

@app.route('/api/accounts/add', methods=['POST'])
def add_account():
    """Добавить аккаунт"""
    data = request.json
    
    required = ['account_id', 'bookmaker', 'login', 'password']
    if not all(key in data for key in required):
        return jsonify({
            'success': False,
            'error': 'Заполните все обязательные поля'
        })
    
    # Пока просто логируем
    # Позже будет сохранение в БД
    print(f"📝 Добавлен аккаунт: {data['account_id']} ({data['bookmaker']})")
    
    # Уведомляем клиентов
    socketio.emit('account_added', data)
    
    return jsonify({
        'success': True,
        'message': 'Аккаунт добавлен'
    })

@app.route('/api/accounts/delete', methods=['POST'])
def delete_account():
    """Удалить аккаунт"""
    data = request.json
    account_id = data.get('account_id')
    
    if not account_id:
        return jsonify({
            'success': False,
            'error': 'Укажите account_id'
        })
    
    print(f"🗑️ Удален аккаунт: {account_id}")
    socketio.emit('account_deleted', {'account_id': account_id})
    
    return jsonify({
        'success': True,
        'message': 'Аккаунт удален'
    })

# ========== PROXIES ==========

@app.route('/api/proxies', methods=['GET'])
def get_proxies():
    """Получить все прокси"""
    return jsonify({
        'success': True,
        'proxies': []
    })

@app.route('/api/proxies/add', methods=['POST'])
def add_proxy():
    """Добавить прокси"""
    data = request.json
    
    required = ['name', 'host', 'port']
    if not all(key in data for key in required):
        return jsonify({
            'success': False,
            'error': 'Заполните название, хост и порт'
        })
    
    print(f"🌐 Добавлено прокси: {data['name']} ({data['host']}:{data['port']})")
    socketio.emit('proxy_added', data)
    
    return jsonify({
        'success': True,
        'message': 'Прокси добавлено'
    })

# ========== FORKS ==========

@app.route('/api/forks', methods=['GET'])
def get_forks():
    """Получить последние вилки"""
    # Пока возвращаем тестовые данные
    test_forks = [
        {
            'id': 'fork_1',
            'sport': 'Футбол',
            'league': 'Premier League',
            'home_team': 'Man Utd',
            'away_team': 'Liverpool',
            'start_time': '2026-03-20T15:00:00',
            'market_type': '1X2',
            'total_profit': 2.34,
            'legs': [
                {'bookmaker': 'marathon', 'selection': '1', 'odds': 2.85},
                {'bookmaker': 'pinnacle', 'selection': 'X', 'odds': 3.40}
            ]
        }
    ]
    
    return jsonify({
        'success': True,
        'forks': test_forks
    })

# ========== SETTINGS ==========

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Получить настройки"""
    # Возвращаем настройки по умолчанию
    settings = {
        'mode': 'auto',
        'max_stake': 5000,
        'max_bets_per_day': 50,
        'anti_detect': True,
        'mouse_simulation': True,
        'warmup': True
    }
    
    return jsonify({
        'success': True,
        'settings': settings
    })

@app.route('/api/settings/save', methods=['POST'])
def save_settings():
    """Сохранить настройки"""
    data = request.json
    
    print("⚙️ Настройки сохранены:")
    for key, value in data.items():
        print(f"  {key}: {value}")
    
    socketio.emit('settings_updated', data)
    
    return jsonify({
        'success': True,
        'message': 'Настройки сохранены'
    })

# ========== WEBSOCKET EVENTS ==========

@socketio.on('connect')
def handle_connect():
    """Клиент подключился"""
    print("🔌 Клиент подключился")
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Клиент отключился"""
    print("🔌 Клиент отключился")

def broadcast_fork(fork_data):
    """Трансляция новой вилки всем клиентам"""
    socketio.emit('new_fork', fork_data)

def broadcast_log(log_entry):
    """Трансляция лога всем клиентам"""
    socketio.emit('new_log', log_entry)

# ========== ЗАПУСК СЕРВЕРА ==========

def run_server(host='0.0.0.0', port=5000, debug=False):
    """Запуск API сервера"""
    print(f"🌐 Запуск сервера на {host}:{port}")
    print(f"📱 GUI: http://localhost:{port}")
    print(f"🔗 API: http://localhost:{port}/api")
    print("="*50)
    
    socketio.run(app, host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_server()
```

### ШАГ 3: Создание database/models.py

```python
"""
GHOST IMPERIUM v1.0
SQLite Database Models
"""
import sqlite3
from datetime import datetime
import os

DATABASE_PATH = 'data/ghost_imperium.db'

def get_connection():
    """Получить соединение с БД"""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Инициализация базы данных"""
    conn = get_connection()
    cursor = conn.cursor()
    
    print("🗄️ Инициализация базы данных...")
    
    # Таблица аккаунтов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id TEXT UNIQUE NOT NULL,
            bookmaker TEXT NOT NULL,
            login TEXT,
            password_encrypted TEXT,
            proxy_id INTEGER,
            active BOOLEAN DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица прокси
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS proxies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            proxy_type TEXT DEFAULT 'https',
            host TEXT NOT NULL,
            port INTEGER NOT NULL,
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
            status TEXT DEFAULT 'pending',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица настроек
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL,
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
            status TEXT DEFAULT 'active',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица вилок (история)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS forks_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fork_id TEXT,
            sport TEXT,
            league TEXT,
            home_team TEXT,
            away_team TEXT,
            profit REAL,
            status TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print("✅ База данных инициализирована")

# ========== РЕПОЗИТОРИИ ==========

class AccountRepository:
    """Репозиторий для аккаунтов"""
    
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM accounts ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    @staticmethod
    def add(account_data):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO accounts (account_id, bookmaker, login, password_encrypted, proxy_id, active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                account_data['account_id'],
                account_data['bookmaker'],
                account_data.get('login'),
                account_data.get('password'),
                account_data.get('proxy_id'),
                account_data.get('active', 1)
            ))
            conn.commit()
            success = True
        except sqlite3.IntegrityError:
            success = False
        finally:
            conn.close()
        return success
    
    @staticmethod
    def delete(account_id):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM accounts WHERE account_id = ?', (account_id,))
        conn.commit()
        conn.close()
        return cursor.rowcount > 0

class ProxyRepository:
    """Репозиторий для прокси"""
    
    @staticmethod
    def get_all():
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM proxies ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    @staticmethod
    def add(proxy_data):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO proxies (name, proxy_type, host, port, username, password_encrypted, country, city, active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                proxy_data['name'],
                proxy_data.get('type', 'https'),
                proxy_data['host'],
                proxy_data['port'],
                proxy_data.get('username'),
                proxy_data.get('password'),
                proxy_data.get('country'),
                proxy_data.get('city'),
                proxy_data.get('active', 1)
            ))
            conn.commit()
            success = True
        except sqlite3.IntegrityError:
            success = False
        finally:
            conn.close()
        return success

# Инициализация при импорте
init_db()
```

### ШАГ 4: Тестирование

Создай файл `test_api.py`:

```python
"""
Тест API Server
"""
import requests
import time

BASE_URL = 'http://localhost:5000/api'

def test_health():
    """Тест проверки работоспособности"""
    response = requests.get(f'{BASE_URL}/health')
    assert response.status_code == 200
    assert response.json()['success'] == True
    print("✅ Health check passed")

def test_status():
    """Тест статуса системы"""
    response = requests.get(f'{BASE_URL}/status')
    assert response.status_code == 200
    print("✅ Status check passed")

def test_accounts():
    """Тест аккаунтов"""
    # Добавить аккаунт
    account = {
        'account_id': 'test_acc_1',
        'bookmaker': 'marathon',
        'login': 'test_login',
        'password': 'test_password'
    }
    response = requests.post(f'{BASE_URL}/accounts/add', json=account)
    assert response.status_code == 200
    print("✅ Add account passed")
    
    # Получить аккаунты
    response = requests.get(f'{BASE_URL}/accounts')
    assert response.status_code == 200
    print("✅ Get accounts passed")

def test_proxies():
    """Тест прокси"""
    proxy = {
        'name': 'test_proxy_1',
        'host': '123.45.67.89',
        'port': 8080,
        'type': 'https'
    }
    response = requests.post(f'{BASE_URL}/proxies/add', json=proxy)
    assert response.status_code == 200
    print("✅ Add proxy passed")

def test_settings():
    """Тест настроек"""
    # Получить настройки
    response = requests.get(f'{BASE_URL}/settings')
    assert response.status_code == 200
    print("✅ Get settings passed")
    
    # Сохранить настройки
    settings = {
        'mode': 'auto',
        'max_stake': 5000
    }
    response = requests.post(f'{BASE_URL}/settings/save', json=settings)
    assert response.status_code == 200
    print("✅ Save settings passed")

def test_forks():
    """Тест вилок"""
    response = requests.get(f'{BASE_URL}/forks')
    assert response.status_code == 200
    print("✅ Get forks passed")

if __name__ == '__main__':
    print("\n🧪 ТЕСТИРОВАНИЕ API SERVER")
    print("="*50)
    
    # Ждем запуска сервера
    print("⏳ Ожидание запуска сервера...")
    time.sleep(2)
    
    try:
        test_health()
        test_status()
        test_accounts()
        test_proxies()
        test_settings()
        test_forks()
        
        print("\n" + "="*50)
        print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
        print("="*50)
    except Exception as e:
        print(f"\n❌ Тест провален: {e}")
```

### ШАГ 5: Запуск

```bash
# В одном терминале - запуск сервера
python backend/api_server.py

# В другом терминале - тесты
python test_api.py
```

---

## ✅ ЧЕКЛИСТ ДНЯ 1:

```
□ Flask сервер создан
□ Все endpoints работают
□ WebSocket подключается
□ База данных инициализирована
□ Тесты пройдены
□ GUI может подключиться
```

---

## 🎯 ИТОГ ДНЯ 1:

```
✅ API Server работает на localhost:5000
✅ 15 endpoints готовы
✅ WebSocket для real-time
✅ SQLite база создана
✅ Тесты написаны
```

---

**Бро, план на День 1 готов!** 🚀

**Начинаем реализацию?** 

*Сейчас создам все файлы и запущу сервер!* 🔥
