"""
Forks History Database
База данных для истории вилок и статистики
"""
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os


class ForksHistoryDB:
    """База данных истории вилок"""

    def __init__(self, db_path: str = "data/forks_history.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_database()

    def _init_database(self):
        """Инициализация БД"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # История вилок
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS forks_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fork_id TEXT UNIQUE,
                sport TEXT,
                league TEXT,
                home_team TEXT,
                away_team TEXT,
                start_time DATETIME,
                is_live BOOLEAN,
                market_type TEXT,
                total_profit REAL,
                confidence REAL,
                legs_json TEXT,
                bookmakers TEXT,
                status TEXT DEFAULT 'found',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Миграция на новые столбцы (если БД создана ранее)
        cursor.execute("PRAGMA table_info(forks_history)")
        cols = {row[1] for row in cursor.fetchall()}
        if "legs_json" not in cols:
            cursor.execute("ALTER TABLE forks_history ADD COLUMN legs_json TEXT")

        # История ставок
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bets_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fork_id TEXT,
                account_id TEXT,
                bookmaker TEXT,
                event TEXT,
                market TEXT,
                selection TEXT,
                odds REAL,
                stake REAL,
                profit REAL,
                status TEXT,
                placed_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Статистика по аккаунтам
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS account_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                bookmaker TEXT,
                total_bets INTEGER DEFAULT 0,
                won_bets INTEGER DEFAULT 0,
                lost_bets INTEGER DEFAULT 0,
                total_profit REAL DEFAULT 0,
                roi REAL DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Статистика по дням
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE,
                total_forks INTEGER,
                placed_bets INTEGER,
                won_bets INTEGER,
                total_profit REAL,
                roi REAL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Индексы для скорости
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_forks_sport ON forks_history(sport)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_forks_profit ON forks_history(total_profit)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_forks_created ON forks_history(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bets_fork ON bets_history(fork_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_daily_date ON daily_stats(date)")

        conn.commit()
        conn.close()

    def save_fork(self, fork: Dict[str, Any]):
        """Сохранение вилки в историю"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        bookmakers = json.dumps([leg.get("bookmaker", "") for leg in fork.get("legs", [])])
        legs_json = json.dumps(fork.get("legs", []), ensure_ascii=False)

        cursor.execute("""
            INSERT OR REPLACE INTO forks_history 
            (fork_id, sport, league, home_team, away_team, start_time, is_live, 
             market_type, total_profit, confidence, legs_json, bookmakers, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            fork.get("id", ""),
            fork.get("sport", ""),
            fork.get("league", ""),
            fork.get("home_team", ""),
            fork.get("away_team", ""),
            fork.get("start_time", ""),
            fork.get("is_live", False),
            fork.get("market_type", ""),
            fork.get("total_profit", 0),
            fork.get("confidence", 0),
            legs_json,
            bookmakers,
            fork.get("status", "found")
        ))

        conn.commit()
        conn.close()

    def save_bet(self, bet: Dict[str, Any]):
        """Сохранение ставки в историю"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO bets_history 
            (fork_id, account_id, bookmaker, event, market, selection, odds, stake, profit, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            bet.get("fork_id", ""),
            bet.get("account_id", ""),
            bet.get("bookmaker", ""),
            bet.get("event", ""),
            bet.get("market", ""),
            bet.get("selection", ""),
            bet.get("odds", 0),
            bet.get("stake", 0),
            bet.get("profit", 0),
            bet.get("status", "pending")
        ))

        conn.commit()
        conn.close()

    def get_forks_history(self, limit: int = 100, sport: Optional[str] = None) -> List[Dict]:
        """Получение истории вилок"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM forks_history"
        params = []

        if sport:
            query += " WHERE sport = ?"
            params.append(sport)

        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        result = [dict(row) for row in rows]

        # Удобное представление: добавим `legs` из `legs_json`
        for row in result:
            legs_json = row.get("legs_json")
            if legs_json:
                try:
                    row["legs"] = json.loads(legs_json)
                except Exception:
                    row["legs"] = []
            else:
                row["legs"] = []

        conn.close()

        return result

    def get_statistics(self) -> Dict[str, Any]:
        """Получение общей статистики"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Общая статистика
        cursor.execute("""
            SELECT 
                COUNT(*) as total_forks,
                SUM(total_profit) as total_profit,
                AVG(total_profit) as avg_profit
            FROM forks_history
        """)
        total = dict(cursor.fetchone())

        # Статистика по ставкам
        cursor.execute("""
            SELECT 
                COUNT(*) as total_bets,
                SUM(profit) as total_profit,
                AVG(profit) as avg_profit,
                SUM(CASE WHEN status = 'won' THEN 1 ELSE 0 END) as won_bets
            FROM bets_history
        """)
        bets = dict(cursor.fetchone())

        # ROI
        cursor.execute("""
            SELECT AVG(roi) as avg_roi FROM account_stats
        """)
        roi_row = cursor.fetchone()
        avg_roi = dict(roi_row)["avg_roi"] if roi_row else 0

        conn.close()

        return {
            "total_forks": total.get("total_forks", 0),
            "total_profit": total.get("total_profit", 0),
            "avg_profit": total.get("avg_profit", 0),
            "total_bets": bets.get("total_bets", 0),
            "bets_profit": bets.get("total_profit", 0),
            "won_bets": bets.get("won_bets", 0),
            "avg_roi": avg_roi or 0
        }

    def get_daily_stats(self, days: int = 30) -> List[Dict]:
        """Получение статистики по дням"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("""
            SELECT date, total_forks, total_profit, roi
            FROM daily_stats
            ORDER BY date DESC
            LIMIT ?
        """, (days,))

        result = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return result

    def update_account_stats(self, account_id: str, bookmaker: str, profit: float):
        """Обновление статистики аккаунта"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO account_stats
            (account_id, bookmaker, total_bets, won_bets, lost_bets, total_profit, roi, last_updated)
            SELECT 
                ?, ?,
                COALESCE(total_bets, 0) + 1,
                CASE WHEN ? > 0 THEN COALESCE(won_bets, 0) + 1 ELSE COALESCE(won_bets, 0) END,
                CASE WHEN ? <= 0 THEN COALESCE(lost_bets, 0) + 1 ELSE COALESCE(lost_bets, 0) END,
                COALESCE(total_profit, 0) + ?,
                ((COALESCE(total_profit, 0) + ?) / NULLIF(COALESCE(total_bets, 0) + 1, 0)) * 100,
                CURRENT_TIMESTAMP
            FROM account_stats
            WHERE account_id = ? AND bookmaker = ?
        """, (account_id, bookmaker, profit, profit, profit, profit, account_id, bookmaker))

        conn.commit()
        conn.close()


# Глобальная БД
forks_history_db = ForksHistoryDB()
