"""
Demo Mode - Тестирование без реальных данных
Симулирует проверку баланса для демонстрации
"""
import asyncio
import random
from datetime import datetime
from loguru import logger
import os


class DemoBalanceChecker:
    """Демо проверка баланса (для тестирования без реальных данных)"""

    def __init__(self):
        self.sessions_dir = "data/sessions"
        self.debug_dir = "data/debug"
        os.makedirs(self.sessions_dir, exist_ok=True)
        os.makedirs(self.debug_dir, exist_ok=True)

    async def check_balance_demo(
        self,
        account_id: str,
        bookmaker: str
    ) -> float:
        """
        Демо проверка баланса (симуляция)
        
        Args:
            account_id: ID аккаунта
            bookmaker: БК
        
        Returns:
            Симулированный баланс
        """
        logger.info(f"📡 [DEMO] Проверка {bookmaker} ({account_id})...")
        
        # Симуляция задержки (как при реальной проверке)
        await asyncio.sleep(random.uniform(2, 5))
        
        # Генерация реалистичного баланса
        balance = random.uniform(5000, 50000)
        
        logger.info(f"✅ [DEMO] Баланс: {balance:,.2f}₽")
        
        # Сохранение "сессии"
        self._save_demo_session(account_id, bookmaker, balance)
        
        return balance

    def _save_demo_session(self, account_id: str, bookmaker: str, balance: float):
        """Сохранение демо сессии"""
        session_data = {
            "account_id": account_id,
            "bookmaker": bookmaker,
            "balance": balance,
            "timestamp": datetime.now().isoformat(),
            "demo": True
        }
        
        filepath = f"{self.sessions_dir}/{account_id}_demo.json"
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"💾 [DEMO] Сессия сохранена: {filepath}")


# Глобальный демо чекер
demo_checker = DemoBalanceChecker()
