"""
Database Models
SQLite база данных для аккаунтов и балансов
"""
import sqlite3
from datetime import datetime
from loguru import logger
import os


def init_db(db_path: str = "data/ghost_imperium.db"):
    """Инициализация базы данных"""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Таблица аккаунтов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bk_name TEXT NOT NULL,
            login TEXT NOT NULL,
            password TEXT NOT NULL,
            proxy TEXT,
            balance REAL DEFAULT 0.0,
            status TEXT DEFAULT 'IDLE',
            last_check TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Таблица лимитов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            max_stake REAL DEFAULT 0.0,
            currency TEXT DEFAULT 'RUB',
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    ''')
    
    # Таблица истории балансов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS balance_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER,
            balance REAL,
            checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info(f"✅ База данных инициализирована: {db_path}")


class AccountDB:
    """Работа с базой аккаунтов"""
    
    def __init__(self, db_path: str = "data/ghost_imperium.db"):
        self.db_path = db_path
    
    def _get_connection(self):
        """Получение подключения"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def add_account(self, bk_name: str, login: str, password: str, proxy: str = None):
        """Добавление аккаунта"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO accounts (bk_name, login, password, proxy, status)
            VALUES (?, ?, ?, ?, 'IDLE')
        ''', (bk_name, login, password, proxy))
        
        conn.commit()
        conn.close()
        logger.info(f"✅ Аккаунт добавлен: {bk_name} ({login})")
    
    def get_all_accounts(self):
        """Получение всех аккаунтов"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM accounts ORDER BY id')
        accounts = cursor.fetchall()
        
        conn.close()
        return [dict(acc) for acc in accounts]
    
    def update_balance(self, account_id: int, balance: float):
        """Обновление баланса"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE accounts 
            SET balance = ?, status = 'ACTIVE', last_check = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (balance, account_id))
        
        # Сохраняем историю
        cursor.execute('''
            INSERT INTO balance_history (account_id, balance)
            VALUES (?, ?)
        ''', (account_id, balance))
        
        conn.commit()
        conn.close()
        logger.info(f"💰 Баланс обновлен: аккаунт {account_id} = {balance}₽")
    
    def update_limit(self, account_id: int, max_stake: float, currency: str = 'RUB'):
        """Обновление лимита"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO limits (account_id, max_stake, currency)
            VALUES (?, ?, ?)
        ''', (account_id, max_stake, currency))
        
        conn.commit()
        conn.close()
        logger.info(f"⚠️ Лимит обновлен: аккаунт {account_id} = {max_stake} {currency}")
    
    def get_account_limits(self, account_id: int) -> float:
        """Получение последнего лимита"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT max_stake FROM limits 
            WHERE account_id = ? 
            ORDER BY checked_at DESC 
            LIMIT 1
        ''', (account_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result['max_stake'] if result else 0.0


# Глобальный объект
account_db = AccountDB()
