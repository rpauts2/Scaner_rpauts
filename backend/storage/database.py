"""
SQLite Database Module
Централизованное хранилище для статистики и истории
"""
import sqlite3
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime, timedelta
from loguru import logger
import json
from pathlib import Path


class Database:
    """
    SQLite база данных для хранения статистики
    """
    
    def __init__(self, db_path: str = "data/vilki.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        logger.info(f"📊 База данных подключена: {db_path}")
    
    def _create_tables(self):
        """Создание таблиц"""
        cursor = self.conn.cursor()
        
        # История ставок
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                account_id TEXT,
                bookmaker TEXT,
                event_id TEXT,
                sport TEXT,
                league TEXT,
                home_team TEXT,
                away_team TEXT,
                market TEXT,
                selection TEXT,
                odds REAL,
                stake REAL,
                potential_profit REAL,
                actual_profit REAL,
                status TEXT,
                bet_type TEXT,
                chain_id TEXT,
                metadata TEXT
            )
        """)
        
        # Индексы для ускорения
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bets_timestamp ON bets(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bets_bookmaker ON bets(bookmaker)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bets_account ON bets(account_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bets_status ON bets(status)")
        
        # Вилки и коридоры
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                type TEXT,
                sport TEXT,
                league TEXT,
                home_team TEXT,
                away_team TEXT,
                total_profit REAL,
                confidence REAL,
                status TEXT,
                metadata TEXT
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_timestamp ON opportunities(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_opp_type ON opportunities(type)")
        
        # Статистика аккаунтов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS account_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT UNIQUE,
                bookmaker TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                initial_balance REAL,
                current_balance REAL,
                total_bets INTEGER,
                won_bets INTEGER,
                lost_bets INTEGER,
                total_profit REAL,
                roi REAL,
                trust_score REAL,
                max_stake_limit REAL,
                status TEXT,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_acc_bookmaker ON account_stats(bookmaker)")
        
        # Сессии
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                bookmaker TEXT,
                started_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                ended_at DATETIME,
                duration_seconds INTEGER,
                bets_placed INTEGER,
                profit REAL,
                status TEXT
            )
        """)
        
        # Лимиты и порезки
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS limit_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                account_id TEXT,
                bookmaker TEXT,
                old_limit REAL,
                new_limit REAL,
                change_percent REAL,
                reason TEXT
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_limit_account ON limit_history(account_id)")
        
        # Бонусы и фрибеты
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bonuses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                bookmaker TEXT,
                account_id TEXT,
                bonus_type TEXT,
                amount REAL,
                wagering_requirement REAL,
                status TEXT,
                activated_at DATETIME,
                wagered_amount REAL,
                withdrawn_amount REAL
            )
        """)
        
        self.conn.commit()
    
    # ========== BETS ==========
    
    def add_bet(self, bet_data: Dict[str, Any]) -> int:
        """Добавление ставки"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO bets (
                account_id, bookmaker, event_id, sport, league,
                home_team, away_team, market, selection,
                odds, stake, potential_profit, actual_profit,
                status, bet_type, chain_id, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bet_data.get('account_id'),
            bet_data.get('bookmaker'),
            bet_data.get('event_id'),
            bet_data.get('sport'),
            bet_data.get('league'),
            bet_data.get('home_team'),
            bet_data.get('away_team'),
            bet_data.get('market'),
            bet_data.get('selection'),
            bet_data.get('odds'),
            bet_data.get('stake'),
            bet_data.get('potential_profit'),
            bet_data.get('actual_profit', 0),
            bet_data.get('status', 'pending'),
            bet_data.get('bet_type', 'single'),
            bet_data.get('chain_id'),
            json.dumps(bet_data.get('metadata', {}))
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def update_bet(self, bet_id: int, updates: Dict[str, Any]):
        """Обновление ставки"""
        cursor = self.conn.cursor()
        
        set_clause = ', '.join(f"{key} = ?" for key in updates.keys())
        values = list(updates.values()) + [bet_id]
        
        cursor.execute(f"""
            UPDATE bets SET {set_clause}, status = ?
            WHERE id = ?
        """, values + ['completed'])
        
        self.conn.commit()
    
    def get_bets(self, filters: Dict[str, Any] = None, limit: int = 100) -> List[Dict]:
        """Получение ставок с фильтрами"""
        cursor = self.conn.cursor()
        
        query = "SELECT * FROM bets WHERE 1=1"
        params = []
        
        if filters:
            if filters.get('account_id'):
                query += " AND account_id = ?"
                params.append(filters['account_id'])
            
            if filters.get('bookmaker'):
                query += " AND bookmaker = ?"
                params.append(filters['bookmaker'])
            
            if filters.get('status'):
                query += " AND status = ?"
                params.append(filters['status'])
            
            if filters.get('days'):
                query += " AND timestamp >= datetime('now', ?)"
                params.append(f"-{filters['days']} days")
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    # ========== STATISTICS ==========
    
    def get_total_stats(self, days: int = 30) -> Dict[str, Any]:
        """Общая статистика"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_bets,
                SUM(stake) as total_staked,
                SUM(actual_profit) as total_profit,
                AVG(odds) as avg_odds,
                SUM(CASE WHEN status = 'won' THEN 1 ELSE 0 END) as won_bets,
                SUM(CASE WHEN status = 'lost' THEN 1 ELSE 0 END) as lost_bets
            FROM bets
            WHERE timestamp >= datetime('now', ?)
        """, (f"-{days} days",))
        
        row = cursor.fetchone()
        
        total_bets = row['total_bets'] or 0
        won_bets = row['won_bets'] or 0
        
        return {
            "total_bets": total_bets,
            "total_staked": row['total_staked'] or 0,
            "total_profit": row['total_profit'] or 0,
            "avg_odds": row['avg_odds'] or 0,
            "won_bets": won_bets,
            "lost_bets": row['lost_bets'] or 0,
            "win_rate": won_bets / total_bets if total_bets > 0 else 0,
            "roi": (row['total_profit'] / (row['total_staked'] or 1)) * 100
        }
    
    def get_bookmaker_stats(self, days: int = 30) -> List[Dict]:
        """Статистика по БК"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                bookmaker,
                COUNT(*) as bets_count,
                SUM(stake) as total_staked,
                SUM(actual_profit) as total_profit,
                SUM(CASE WHEN status = 'won' THEN 1 ELSE 0 END) as won_bets,
                AVG(odds) as avg_odds
            FROM bets
            WHERE timestamp >= datetime('now', ?)
            GROUP BY bookmaker
        """, (f"-{days} days",))
        
        results = []
        for row in cursor.fetchall():
            total_bets = row['bets_count']
            won_bets = row['won_bets']
            
            results.append({
                "bookmaker": row['bookmaker'],
                "bets_count": total_bets,
                "total_staked": row['total_staked'],
                "total_profit": row['total_profit'],
                "won_bets": won_bets,
                "win_rate": won_bets / total_bets if total_bets > 0 else 0,
                "avg_odds": row['avg_odds'],
                "roi": (row['total_profit'] / (row['total_staked'] or 1)) * 100
            })
        
        return results
    
    def get_daily_profit(self, days: int = 30) -> List[Dict]:
        """Ежедневный профит"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                DATE(timestamp) as date,
                SUM(actual_profit) as profit,
                COUNT(*) as bets_count
            FROM bets
            WHERE timestamp >= datetime('now', ?)
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
        """, (f"-{days} days",))
        
        return [dict(row) for row in cursor.fetchall()]
    
    # ========== ACCOUNTS ==========
    
    def update_account_stats(self, account_id: str, bookmaker: str, stats: Dict[str, Any]):
        """Обновление статистики аккаунта"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO account_stats (
                account_id, bookmaker, current_balance, total_bets,
                won_bets, lost_bets, total_profit, roi,
                trust_score, max_stake_limit, status, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            account_id,
            bookmaker,
            stats.get('current_balance'),
            stats.get('total_bets'),
            stats.get('won_bets'),
            stats.get('lost_bets'),
            stats.get('total_profit'),
            stats.get('roi'),
            stats.get('trust_score'),
            stats.get('max_stake_limit'),
            stats.get('status', 'active')
        ))
        
        self.conn.commit()
    
    def get_account_stats(self, account_id: str) -> Optional[Dict]:
        """Статистика аккаунта"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM account_stats WHERE account_id = ?", (account_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    # ========== LIMITS ==========
    
    def log_limit_change(
        self,
        account_id: str,
        bookmaker: str,
        old_limit: float,
        new_limit: float,
        reason: str = ""
    ):
        """Логирование изменения лимита"""
        cursor = self.conn.cursor()
        
        change_percent = ((new_limit - old_limit) / old_limit * 100) if old_limit > 0 else 0
        
        cursor.execute("""
            INSERT INTO limit_history (
                account_id, bookmaker, old_limit, new_limit,
                change_percent, reason
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (account_id, bookmaker, old_limit, new_limit, change_percent, reason))
        
        self.conn.commit()
        
        # Алерт если лимит упал сильно
        if change_percent < -50:
            logger.warning(f"⚠️ Лимит упал на {abs(change_percent):.1f}% в {bookmaker}")
    
    # ========== BONUSES ==========
    
    def add_bonus(self, bonus_data: Dict[str, Any]) -> int:
        """Добавление бонуса"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            INSERT INTO bonuses (
                bookmaker, account_id, bonus_type, amount,
                wagering_requirement, status, activated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            bonus_data.get('bookmaker'),
            bonus_data.get('account_id'),
            bonus_data.get('bonus_type'),
            bonus_data.get('amount'),
            bonus_data.get('wagering_requirement'),
            bonus_data.get('status', 'active'),
            bonus_data.get('activated_at')
        ))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def update_bonus(self, bonus_id: int, updates: Dict[str, Any]):
        """Обновление бонуса"""
        set_clause = ', '.join(f"{key} = ?" for key in updates.keys())
        values = list(updates.values()) + [bonus_id]
        
        cursor = self.conn.cursor()
        cursor.execute(f"UPDATE bonuses SET {set_clause} WHERE id = ?", values)
        self.conn.commit()
    
    def get_active_bonuses(self) -> List[Dict]:
        """Активные бонусы"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM bonuses 
            WHERE status = 'active'
            ORDER BY activated_at DESC
        """)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_bonus_stats(self) -> Dict[str, Any]:
        """Статистика по бонусам"""
        cursor = self.conn.cursor()
        
        cursor.execute("""
            SELECT 
                COUNT(*) as total_bonuses,
                SUM(amount) as total_amount,
                SUM(withdrawn_amount) as total_withdrawn,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed
            FROM bonuses
        """)
        
        row = cursor.fetchone()
        
        return {
            "total_bonuses": row['total_bonuses'] or 0,
            "total_amount": row['total_amount'] or 0,
            "total_withdrawn": row['total_withdrawn'] or 0,
            "completed_bonuses": row['completed'] or 0
        }
    
    # ========== EXPORT ==========
    
    def export_to_csv(self, table: str, filepath: str):
        """Экспорт таблицы в CSV"""
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM {table}")
        
        import csv
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Заголовки
            headers = [description[0] for description in cursor.description]
            writer.writerow(headers)
            
            # Данные
            writer.writerows(cursor.fetchall())
        
        logger.info(f"📥 Экспортировано в {filepath}")
    
    def close(self):
        """Закрытие подключения"""
        self.conn.close()
        logger.info("💾 База данных закрыта")


# Глобальный объект
db = Database()
