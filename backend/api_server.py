"""
GHOST IMPERIUM v1.0
API Server - Flask server for GUI ↔ Backend communication
"""
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import asyncio
import sys
import os
from typing import Optional

# Добавляем пути к импортам (чтобы `backend/main.py` и его модули работали как при запуске скрипта)
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)
sys.path.insert(0, BACKEND_DIR)

# Инициализация Flask
app = Flask(__name__)
CORS(app)  # Разрешить CORS для GUI
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

# Импорты
from backend.settings_manager import settings_manager
from backend.storage.forks_history import forks_history_db

# Импорт бонусного API
from backend.bonus.bonus_api import register_bonus_api

# Глобальные переменные (сканер запускается в отдельном потоке с собственным event loop)
running = False
scanner = None
scanner_thread: Optional[threading.Thread] = None
scanner_loop: Optional[asyncio.AbstractEventLoop] = None
scanner_task: Optional["asyncio.Task[None]"] = None

# Последние вилки в памяти (для быстрого ответа /api/forks)
forks_lock = threading.Lock()
latest_forks = []
LATEST_FORKS_LIMIT = 100

def _handle_new_fork(fork_dict):
    """Обработчик найденной вилки: сохраняет в историю и рассылает по WebSocket."""
    global latest_forks

    # 1) Обновляем быстрый кэш
    with forks_lock:
        latest_forks.insert(0, fork_dict)
        latest_forks = latest_forks[:LATEST_FORKS_LIMIT]

    # 2) Пишем в БД (для истории)
    try:
        forks_history_db.save_fork(fork_dict)
    except Exception:
        # Не останавливаем сканер из-за БД
        pass

    # 3) Отправляем событие в UI
    try:
        socketio.emit('new_fork', fork_dict)
    except Exception:
        pass

print("\nGHOST IMPERIUM API Server v1.0")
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

    return jsonify({
        'success': True,
        'status': 'running' if running else 'stopped',
        'stats': stats
    })

def _start_scanner_thread():
    """Запуск VilkiScanner в отдельном потоке (asyncio event loop)."""
    global running, scanner, scanner_thread, scanner_loop, scanner_task

    if running:
        return

    running = True
    # Сбрасываем ссылки на текущие объекты, чтобы stop/start были предсказуемыми при гонках.
    scanner = None
    scanner_loop = None
    scanner_task = None
    with forks_lock:
        latest_forks.clear()

    async def _scanner_main():
        # Импорт внутри корутины, чтобы sys.path был уже расширен в момент загрузки.
        global scanner
        from backend.config import load_config
        from backend.main import VilkiScanner

        cfg = load_config()
        local_scanner = VilkiScanner(cfg, fork_callback=_handle_new_fork)

        # Сохраняем ссылку на сканер так, чтобы stop endpoint мог вызвать local_scanner.stop()
        scanner = local_scanner

        await local_scanner.initialize()

        # Основной цикл (останавливается через local_scanner.stop())
        await local_scanner.run()

    def _thread_target():
        global scanner_loop, scanner_task, running
        loop = asyncio.new_event_loop()
        scanner_loop = loop
        asyncio.set_event_loop(loop)

        scanner_task = loop.create_task(_scanner_main())
        try:
            loop.run_until_complete(scanner_task)
        except asyncio.CancelledError:
            pass
        finally:
            running = False
            try:
                loop.close()
            except Exception:
                pass

    t = threading.Thread(target=_thread_target, daemon=True)
    scanner_thread = t
    t.start()

def _stop_scanner_thread():
    """Остановка запущенного VilkiScanner."""
    global running, scanner, scanner_loop, scanner_task

    running = False

    try:
        if scanner and hasattr(scanner, "stop"):
            scanner.stop()
    except Exception:
        # Остановка может не успеть выполниться — не валим API.
        pass

    # Попробуем также отменить задачу в event loop, если она есть.
    try:
        if scanner_loop and scanner_task and not scanner_task.done():
            scanner_loop.call_soon_threadsafe(scanner_task.cancel)
    except Exception:
        pass

@app.route('/api/start', methods=['POST'])
def start_system():
    """Запуск системы"""
    global running
    
    if running:
        return jsonify({
            'success': False,
            'error': 'System already running'
        })

    _start_scanner_thread()
    
    # Уведомляем клиентов через WebSocket
    socketio.emit('system_started', {'status': 'running'})
    
    print("System started")
    return jsonify({'success': True, 'message': 'System started'})

@app.route('/api/stop', methods=['POST'])
def stop_system():
    """Остановка системы"""
    global running, scanner_task, scanner_thread
    
    # Останавливаем идемпотентно: если задача ещё жива, пытаемся остановить даже когда флаг уже сброшен.
    if not running:
        if (scanner_task and not scanner_task.done()) or (scanner_thread and scanner_thread.is_alive()):
            _stop_scanner_thread()
        else:
            return jsonify({
                'success': False,
                'error': 'System already stopped'
            })
    else:
        _stop_scanner_thread()

    # Уведомляем клиентов через WebSocket
    socketio.emit('system_stopped', {'status': 'stopped'})
    
    print("System stopped")
    return jsonify({'success': True, 'message': 'System stopped'})

@app.route('/api/scanner/start', methods=['POST'])
def start_scanner_route():
    """Запуск сканера вилок (явная команда)."""
    return start_system()

@app.route('/api/scanner/stop', methods=['POST'])
def stop_scanner_route():
    """Остановка сканера вилок (явная команда)."""
    return stop_system()

# ========== ACCOUNTS ==========

@app.route('/api/accounts', methods=['GET'])
def get_accounts():
    """Получить все аккаунты"""
    accounts = settings_manager.get_bookmaker_accounts()
    return jsonify({
        'success': True,
        'accounts': accounts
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
    
    # Сохранение в БД
    settings_manager.add_bookmaker_account(
        bookmaker=data['bookmaker'],
        account_id=data['account_id'],
        login=data['login'],
        password=data['password'],
        proxy=data.get('proxy')
    )
    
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
    
    settings_manager.delete_bookmaker_account(account_id)
    socketio.emit('account_deleted', {'account_id': account_id})
    
    return jsonify({
        'success': True,
        'message': 'Аккаунт удален'
    })

@app.route('/api/accounts/login', methods=['POST'])
def login_account():
    """Войти в аккаунт (Playwright-движок зависит от букмекерa)."""
    data = request.json or {}
    account_id = data.get('account_id') or data.get('id')

    if not account_id:
        return jsonify({'success': False, 'error': 'Укажите account_id'}), 400

    creds = settings_manager.get_bookmaker_credentials_by_account_id(account_id)
    if not creds:
        return jsonify({'success': False, 'error': 'Аккаунт не найден'}), 404

    bookmaker = creds.get('bookmaker')
    settings_manager.log_auth_event(
        account_id=account_id,
        bookmaker=bookmaker or "",
        level="info",
        message="Login started",
        details={"source": "api/accounts/login"},
    )
    proxy_str = creds.get('proxy')

    # Если в аккаунте proxy не задан — берём выбранный прокси по умолчанию
    if not proxy_str:
        try:
            active_proxy_id = settings_manager.get_setting('active_proxy_id')
            if active_proxy_id:
                proxy_data = settings_manager.get_proxy_by_id(int(active_proxy_id))
                if proxy_data:
                    scheme = proxy_data.get('type') or 'http'
                    host = proxy_data.get('host')
                    port = proxy_data.get('port')
                    username = proxy_data.get('username') or ''
                    password = proxy_data.get('password')

                    if username and password:
                        proxy_str = f"{scheme}://{username}:{password}@{host}:{port}"
                    elif username:
                        proxy_str = f"{scheme}://{username}@{host}:{port}"
                    elif host and port:
                        proxy_str = f"{scheme}://{host}:{port}"
        except Exception:
            proxy_str = None

    try:
        # Импорт внутри endpoint, чтобы не тащить playwright при старте API
        import asyncio
        from account_manager import Account, AuthManager

        auth_manager = AuthManager()
        engine = auth_manager.get_engine(bookmaker)
        if not engine:
            return jsonify({'success': False, 'error': f'Движок для {bookmaker} не найден'}), 400

        account = Account(
            id=account_id,
            bookmaker=bookmaker,
            login=creds.get('login', ''),
            password=creds.get('password', ''),
            proxy=proxy_str,
        )

        loop = asyncio.new_event_loop()
        try:
            result = loop.run_until_complete(engine.login(account))
        finally:
            loop.close()

        success = bool(getattr(result, 'success', False))
        message = getattr(result, 'message', '') or ''
        balance = getattr(result, 'balance', None)

        settings_manager.update_account_auth_state(
            account_id,
            success=success,
            balance=balance,
            error_message=message if not success else None,
        )
        settings_manager.log_auth_event(
            account_id=account_id,
            bookmaker=bookmaker or "",
            level="info" if success else "error",
            message=message or ("Login success" if success else "Login failed"),
            details={"balance": balance},
        )

        return jsonify({
            'success': success,
            'message': message,
            'balance': balance,
            'account_id': account_id,
        })
    except Exception as e:
        settings_manager.update_account_auth_state(
            account_id,
            success=False,
            error_message=str(e),
        )
        settings_manager.log_auth_event(
            account_id=account_id,
            bookmaker=bookmaker or "",
            level="error",
            message="Login exception",
            details={"error": str(e)},
        )
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/accounts/auth-logs', methods=['GET'])
def get_accounts_auth_logs():
    """Получение логов авторизации для UI/диагностики."""
    account_id = request.args.get('account_id')
    try:
        limit = int(request.args.get('limit', '100'))
    except ValueError:
        limit = 100

    logs = settings_manager.get_auth_logs(account_id=account_id, limit=max(1, min(limit, 500)))
    return jsonify({
        'success': True,
        'logs': logs,
    })

# ========== PROXIES ==========

@app.route('/api/proxies', methods=['GET'])
def get_proxies():
    """Получить все прокси"""
    proxies = settings_manager.get_all_proxies()
    return jsonify({
        'success': True,
        'proxies': proxies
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
    
    # Сохранение в БД
    settings_manager.add_proxy(
        name=data['name'],
        proxy_type=data.get('type', 'https'),
        host=data['host'],
        port=int(data['port']),
        username=data.get('username'),
        password=data.get('password'),
        country=data.get('country'),
        city=data.get('city')
    )
    
    socketio.emit('proxy_added', data)
    
    return jsonify({
        'success': True,
        'message': 'Прокси добавлено'
    })

@app.route('/api/proxies/delete', methods=['POST'])
def delete_proxy():
    """Удалить прокси по имени."""
    data = request.json or {}
    name = data.get('name')
    if not name:
        return jsonify({'success': False, 'error': 'Укажите name'}), 400

    try:
        settings_manager.delete_proxy(name)
        socketio.emit('proxy_deleted', {'name': name})
        return jsonify({'success': True, 'message': 'Прокси удалено'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/proxies/select', methods=['POST'])
def select_proxy():
    """Выбрать прокси по умолчанию (used when account.proxy is empty)."""
    data = request.json or {}
    proxy_id = data.get('proxy_id')
    if proxy_id is None:
        return jsonify({'success': False, 'error': 'Укажите proxy_id'}), 400

    try:
        settings_manager.set_setting('active_proxy_id', int(proxy_id))
        return jsonify({'success': True, 'message': 'Прокси выбран'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/bets/place', methods=['POST'])
def place_bet():
    """Минимальная ставка: сохраняем в bets_history (исполнение не интегрировано)."""
    data = request.json or {}
    try:
        bet = {
            'fork_id': data.get('fork_id', ''),
            'account_id': data.get('account_id', ''),
            'bookmaker': data.get('bookmaker', ''),
            'event': data.get('event', ''),
            'market': data.get('market', ''),
            'selection': data.get('selection', ''),
            'odds': float(data.get('odds', 0) or 0),
            'stake': float(data.get('stake', 0) or 0),
            'profit': float(data.get('profit', 0) or 0),
            'status': data.get('status', 'placed'),
        }

        forks_history_db.save_bet(bet)

        # Здесь реальное размещение ставок не реализовано
        return jsonify({
            'success': True,
            'message': 'Bet stored. Real execution is not implemented in this build.',
            'bet': bet,
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ========== FORKS ==========

@app.route('/api/forks', methods=['GET'])
def get_forks():
    """Получить последние вилки"""
    with forks_lock:
        forks = list(latest_forks)

    # Если кэша ещё нет (сканер не запускался) - читаем из истории в БД.
    if not forks:
        try:
            forks = forks_history_db.get_forks_history(limit=50)
        except Exception:
            forks = []

    return jsonify({'success': True, 'forks': forks})

# ========== SETTINGS ==========

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Получить настройки"""
    settings = settings_manager.get_all_settings()
    return jsonify({
        'success': True,
        'settings': settings
    })

@app.route('/api/settings/save', methods=['POST'])
def save_settings():
    """Сохранить настройки"""
    data = request.json
    
    # Сохранение каждой настройки в БД
    for key, value in data.items():
        settings_manager.set_setting(key, value)
    
    socketio.emit('settings_updated', data)
    
    return jsonify({
        'success': True,
        'message': 'Настройки сохранены в базу данных'
    })

# ========== WEBSOCKET EVENTS ==========

@socketio.on('connect')
def handle_connect():
    """Клиент подключился"""
    print("Client connected")
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    """Клиент отключился"""
    print("Client disconnected")

def broadcast_fork(fork_data):
    """Трансляция новой вилки всем клиентам"""
    socketio.emit('new_fork', fork_data)

def broadcast_log(log_entry):
    """Трансляция лога всем клиентам"""
    socketio.emit('new_log', log_entry)

# ========== ЗАПУСК СЕРВЕРА ==========

def run_server(host='0.0.0.0', port=5000, debug=False):
    """Запуск API сервера"""
    # Регистрация бонусного API
    register_bonus_api(app)
    
    print(f"Starting server on {host}:{port}")
    print(f"GUI: http://localhost:{port}")
    print(f"API: http://localhost:{port}/api")
    print(f"Bonus API: http://localhost:{port}/api/bonus")
    print("="*50)
    
    socketio.run(app, host=host, port=port, debug=debug)

if __name__ == '__main__':
    run_server()
