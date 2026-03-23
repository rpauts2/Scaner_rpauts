"""
Settings Manager
Профессиональное управление настройками через GUI
Все настройки сохраняются в БД SQLite
"""
import sqlite3
import json
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger

# Абсолютный путь к директории проекта
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(PROJECT_ROOT, 'data', 'settings.db')


class SettingsManager:
    """
    Менеджер настроек
    ВСЕ настройки через GUI, сохраняются в БД
    """
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self._init_database()
        logger.info("✅ Settings Manager инициализирован")
    
    def _init_database(self):
        """Инициализация базы настроек"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица общих настроек
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS general_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                category TEXT,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица аккаунтов БК
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookmaker_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bookmaker TEXT NOT NULL,
                account_id TEXT UNIQUE NOT NULL,
                login TEXT NOT NULL,
                password_encrypted TEXT NOT NULL,
                proxy TEXT,
                active BOOLEAN DEFAULT 1,
                balance REAL,
                last_login DATETIME,
                last_error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Миграция: добавляем `proxy`, если БД создана раньше
        cursor.execute("PRAGMA table_info(bookmaker_accounts)")
        cols = {row[1] for row in cursor.fetchall()}
        if "proxy" not in cols:
            cursor.execute("ALTER TABLE bookmaker_accounts ADD COLUMN proxy TEXT")
        if "balance" not in cols:
            cursor.execute("ALTER TABLE bookmaker_accounts ADD COLUMN balance REAL")
        if "last_login" not in cols:
            cursor.execute("ALTER TABLE bookmaker_accounts ADD COLUMN last_login DATETIME")
        if "last_error" not in cols:
            cursor.execute("ALTER TABLE bookmaker_accounts ADD COLUMN last_error TEXT")
        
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
        
        # Таблица стратегий
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS strategies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                config TEXT NOT NULL,
                active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица логов настроек
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                entity_type TEXT,
                entity_id TEXT,
                details TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Логи авторизации по аккаунтам (для диагностики в UI/API)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS auth_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                bookmaker TEXT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                details TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Добавляем настройки по умолчанию
        self._add_default_settings(cursor)
        
        conn.commit()
        conn.close()
    
    def _add_default_settings(self, cursor):
        """Добавление настроек по умолчанию"""
        defaults = [
            # Система
            ('system_mode', 'auto', 'system'),
            ('max_stake', '5000', 'system'),
            ('max_bets_per_day', '50', 'system'),
            ('min_profit_percent', '1.0', 'system'),
            
            # Защита
            ('anti_detect_enabled', '1', 'protection'),
            ('mouse_simulation_enabled', '1', 'protection'),
            ('warmup_enabled', '1', 'protection'),
            ('active_hours_start', '8', 'protection'),
            ('active_hours_end', '23', 'protection'),
            ('min_break_minutes', '30', 'protection'),
            
            # Бонусы
            ('bonus_hunting_enabled', '1', 'bonus'),
            ('bonus_auto_activation', '1', 'bonus'),
            ('min_bonus_ev', '0.5', 'bonus'),
            
            # Telegram
            ('telegram_enabled', '0', 'notifications'),
            ('telegram_token', '', 'notifications'),
            ('telegram_chat_id', '', 'notifications'),
            ('telegram_critical_only', '0', 'notifications'),
            
            # API
            ('api_host', '0.0.0.0', 'api'),
            ('api_port', '5000', 'api'),
        ]
        
        for key, value, category in defaults:
            cursor.execute('''
                INSERT OR IGNORE INTO general_settings (key, value, category)
                VALUES (?, ?, ?)
            ''', (key, value, category))
    
    # ========== ОБЩИЕ НАСТРОЙКИ ==========
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Получение настройки"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT value FROM general_settings WHERE key = ?', (key,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return row[0]
        return default
    
    def set_setting(self, key: str, value: Any, category: str = 'general'):
        """Установка настройки"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO general_settings (key, value, category, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (key, str(value), category))
        
        # Логирование
        cursor.execute('''
            INSERT INTO settings_log (action, entity_type, entity_id, details)
            VALUES (?, ?, ?, ?)
        ''', ('update', 'setting', key, json.dumps({'value': value, 'category': category})))
        
        conn.commit()
        conn.close()
        
        logger.debug(f"⚙️ Настройка сохранена: {key} = {value}")
    
    def get_all_settings(self) -> Dict[str, Any]:
        """Получение всех настроек"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT key, value, category FROM general_settings')
        rows = cursor.fetchall()
        conn.close()
        
        settings = {}
        for key, value, category in rows:
            # Преобразование типов
            if value.lower() in ('1', 'true', 'yes'):
                value = True
            elif value.lower() in ('0', 'false', 'no'):
                value = False
            elif value.isdigit():
                value = int(value)
            elif self._is_float(value):
                value = float(value)
            
            settings[key] = value
        
        return settings
    
    def _is_float(self, value: str) -> bool:
        """Проверка что строка является float"""
        try:
            # Проверяем что это не IP адрес и не другие строки с точками
            if '.' in value and not value.replace('.', '').isdigit():
                return False
            float(value)
            return True
        except (ValueError, AttributeError):
            return False
    
    # ========== АККАУНТЫ БК ==========
    
    def add_bookmaker_account(self, bookmaker: str, account_id: str, login: str, password: str, proxy: str = None):
        """Добавление аккаунта БК"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Шифрование пароля (простое, для демонстрации)
        from base64 import b64encode
        password_encrypted = b64encode(password.encode()).decode()
        
        cursor.execute('''
            INSERT OR REPLACE INTO bookmaker_accounts 
            (bookmaker, account_id, login, password_encrypted, proxy, active)
            VALUES (?, ?, ?, ?, ?, 1)
        ''', (bookmaker, account_id, login, password_encrypted, proxy))
        
        # Логирование
        cursor.execute('''
            INSERT INTO settings_log (action, entity_type, entity_id, details)
            VALUES (?, ?, ?, ?)
        ''', ('add', 'account', account_id, json.dumps({'bookmaker': bookmaker, 'login': login})))
        
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Аккаунт добавлен: {bookmaker}/{account_id}")
    
    def get_bookmaker_accounts(self) -> List[Dict[str, Any]]:
        """Получение всех аккаунтов"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, bookmaker, account_id, login, proxy, active, balance, last_login, last_error, created_at
            FROM bookmaker_accounts
            ORDER BY bookmaker, account_id
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        accounts = []
        for row in rows:
            accounts.append({
                'id': row[0],
                'bookmaker': row[1],
                'account_id': row[2],
                'login': row[3],
                'proxy': row[4],
                'active': bool(row[5]),
                'balance': row[6],
                'last_login': row[7],
                'last_error': row[8],
                'created_at': row[9]
            })
        
        return accounts
    
    def delete_bookmaker_account(self, account_id: str):
        """Удаление аккаунта"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM bookmaker_accounts WHERE account_id = ?', (account_id,))
        
        # Логирование
        cursor.execute('''
            INSERT INTO settings_log (action, entity_type, entity_id, details)
            VALUES (?, ?, ?, ?)
        ''', ('delete', 'account', account_id, '{}'))
        
        conn.commit()
        conn.close()
        
        logger.info(f"🗑️ Аккаунт удален: {account_id}")
    
    def get_bookmaker_credentials(self, bookmaker: str) -> Optional[Dict[str, str]]:
        """Получение логина/пароля для БК"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT login, password_encrypted, active
            FROM bookmaker_accounts
            WHERE bookmaker = ? AND active = 1
            LIMIT 1
        ''', (bookmaker,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            from base64 import b64decode
            return {
                'login': row[0],
                'password': b64decode(row[1].encode()).decode(),
                'active': bool(row[2])
            }
        
        return None

    def get_bookmaker_credentials_by_account_id(self, account_id: str) -> Optional[Dict[str, str]]:
        """Получение логина/пароля по `account_id` (для API авторизации)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT bookmaker, login, password_encrypted, proxy, active
            FROM bookmaker_accounts
            WHERE account_id = ?
            LIMIT 1
        ''', (account_id,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        from base64 import b64decode
        return {
            'bookmaker': row[0],
            'login': row[1],
            'password': b64decode(row[2].encode()).decode(),
            'proxy': row[3],
            'active': bool(row[4]),
        }

    def update_account_auth_state(
        self,
        account_id: str,
        *,
        success: bool,
        balance: Optional[float] = None,
        error_message: Optional[str] = None
    ):
        """Обновление статуса авторизации аккаунта."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        if success:
            cursor.execute(
                '''
                UPDATE bookmaker_accounts
                SET active = 1, balance = ?, last_login = CURRENT_TIMESTAMP, last_error = NULL
                WHERE account_id = ?
                ''',
                (balance, account_id),
            )
        else:
            cursor.execute(
                '''
                UPDATE bookmaker_accounts
                SET active = 0, last_error = ?
                WHERE account_id = ?
                ''',
                (error_message or "login_failed", account_id),
            )

        conn.commit()
        conn.close()

    def log_auth_event(
        self,
        account_id: str,
        bookmaker: str,
        level: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        """Записывает событие авторизации в `auth_logs`."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            '''
            INSERT INTO auth_logs (account_id, bookmaker, level, message, details)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (
                account_id,
                bookmaker,
                level,
                message,
                json.dumps(details or {}, ensure_ascii=False),
            ),
        )
        conn.commit()
        conn.close()

    def get_auth_logs(self, account_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Получение логов авторизации, опционально для конкретного аккаунта."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if account_id:
            cursor.execute(
                '''
                SELECT id, account_id, bookmaker, level, message, details, created_at
                FROM auth_logs
                WHERE account_id = ?
                ORDER BY id DESC
                LIMIT ?
                ''',
                (account_id, limit),
            )
        else:
            cursor.execute(
                '''
                SELECT id, account_id, bookmaker, level, message, details, created_at
                FROM auth_logs
                ORDER BY id DESC
                LIMIT ?
                ''',
                (limit,),
            )

        rows = cursor.fetchall()
        conn.close()

        result: List[Dict[str, Any]] = []
        for row in rows:
            details = row["details"] or "{}"
            try:
                details_obj = json.loads(details)
            except Exception:
                details_obj = {}
            result.append(
                {
                    "id": row["id"],
                    "account_id": row["account_id"],
                    "bookmaker": row["bookmaker"],
                    "level": row["level"],
                    "message": row["message"],
                    "details": details_obj,
                    "created_at": row["created_at"],
                }
            )
        return result
    
    # ========== ПРОКСИ ==========
    
    def add_proxy(self, name: str, proxy_type: str, host: str, port: int,
                  username: str = None, password: str = None,
                  country: str = None, city: str = None):
        """Добавление прокси"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        password_encrypted = None
        if password:
            from base64 import b64encode
            password_encrypted = b64encode(password.encode()).decode()
        
        cursor.execute('''
            INSERT OR REPLACE INTO proxies 
            (name, proxy_type, host, port, username, password_encrypted, country, city, active)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
        ''', (name, proxy_type, host, port, username, password_encrypted, country, city))
        
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Прокси добавлено: {name}")
    
    def get_all_proxies(self) -> List[Dict[str, Any]]:
        """Получение всех прокси"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, proxy_type, host, port, username, country, city, active
            FROM proxies
            ORDER BY name
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        proxies = []
        for row in rows:
            proxies.append({
                'id': row[0],
                'name': row[1],
                'type': row[2],
                'host': row[3],
                'port': row[4],
                'username': row[5],
                'country': row[6],
                'city': row[7],
                'active': bool(row[8])
            })
        
        return proxies
    
    def delete_proxy(self, name: str):
        """Удаление прокси"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM proxies WHERE name = ?', (name,))
        
        conn.commit()
        conn.close()
        
        logger.info(f"🗑️ Прокси удалено: {name}")

    def get_proxy_by_id(self, proxy_id: int) -> Optional[Dict[str, Any]]:
        """Получение полного прокси по `id` (включая пароль)."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, name, proxy_type, host, port, username, password_encrypted, country, city, active
            FROM proxies
            WHERE id = ?
            LIMIT 1
        ''', (proxy_id,))

        row = cursor.fetchone()
        conn.close()

        if not row:
            return None

        password = None
        if row[6]:
            from base64 import b64decode
            try:
                password = b64decode(row[6].encode()).decode()
            except Exception:
                password = None

        return {
            'id': row[0],
            'name': row[1],
            'type': row[2],
            'host': row[3],
            'port': row[4],
            'username': row[5],
            'password': password,
            'country': row[7],
            'city': row[8],
            'active': bool(row[9]),
        }
    
    # ========== СТРАТЕГИИ ==========
    
    def save_strategy(self, name: str, config: Dict[str, Any]):
        """Сохранение стратегии"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO strategies (name, config, active)
            VALUES (?, ?, 1)
        ''', (name, json.dumps(config)))
        
        conn.commit()
        conn.close()
        
        logger.info(f"✅ Стратегия сохранена: {name}")
    
    def get_strategies(self) -> List[Dict[str, Any]]:
        """Получение всех стратегий"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id, name, config, active FROM strategies ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        strategies = []
        for row in rows:
            strategies.append({
                'id': row[0],
                'name': row[1],
                'config': json.loads(row[2]),
                'active': bool(row[3])
            })
        
        return strategies
    
    # ========== ЛОГИ ==========
    
    def get_settings_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """История изменений настроек"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT action, entity_type, entity_id, details, created_at
            FROM settings_log
            ORDER BY created_at DESC
            LIMIT ?
        ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'action': row[0],
                'entity_type': row[1],
                'entity_id': row[2],
                'details': json.loads(row[3]) if row[3] else {},
                'created_at': row[4]
            })
        
        return history
    
    # ========== ЭКСПОРТ/ИМПОРТ ==========
    
    def export_settings(self, filepath: str):
        """Экспорт настроек в файл"""
        settings = self.get_all_settings()
        accounts = self.get_bookmaker_accounts()
        proxies = self.get_all_proxies()
        
        export_data = {
            'exported_at': datetime.utcnow().isoformat(),
            'settings': settings,
            'accounts': accounts,
            'proxies': proxies
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"📦 Настройки экспортированы: {filepath}")
    
    def import_settings(self, filepath: str):
        """Импорт настроек из файла"""
        with open(filepath, 'r', encoding='utf-8') as f:
            import_data = json.load(f)
        
        # Импорт общих настроек
        for key, value in import_data.get('settings', {}).items():
            self.set_setting(key, value)
        
        # Импорт аккаунтов
        for acc in import_data.get('accounts', []):
            self.add_bookmaker_account(
                acc['bookmaker'],
                acc['account_id'],
                acc['login'],
                '***'  # Пароли не импортируются
            )
        
        # Импорт прокси
        for proxy in import_data.get('proxies', []):
            self.add_proxy(
                proxy['name'],
                proxy['type'],
                proxy['host'],
                proxy['port']
            )
        
        logger.info(f"📥 Настройки импортированы: {filepath}")


# Глобальный менеджер
settings_manager = SettingsManager()


# ========== БЫСТРЫЕ ФУНКЦИИ ДЛЯ GUI ==========

def get_all_settings() -> Dict[str, Any]:
    """Получить все настройки"""
    return settings_manager.get_all_settings()

def save_settings(settings: Dict[str, Any]):
    """Сохранить все настройки"""
    for key, value in settings.items():
        settings_manager.set_setting(key, value)

def add_account(bookmaker: str, account_id: str, login: str, password: str):
    """Добавить аккаунт"""
    settings_manager.add_bookmaker_account(bookmaker, account_id, login, password)

def get_accounts() -> List[Dict[str, Any]]:
    """Получить все аккаунты"""
    return settings_manager.get_bookmaker_accounts()

def delete_account(account_id: str):
    """Удалить аккаунт"""
    settings_manager.delete_bookmaker_account(account_id)

def add_proxy(name: str, proxy_type: str, host: str, port: int, **kwargs):
    """Добавить прокси"""
    settings_manager.add_proxy(name, proxy_type, host, port, **kwargs)

def get_proxies() -> List[Dict[str, Any]]:
    """Получить все прокси"""
    return settings_manager.get_all_proxies()

def delete_proxy(name: str):
    """Удалить прокси"""
    settings_manager.delete_proxy(name)
