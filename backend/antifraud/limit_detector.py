"""
Smart Limit Detector Module
Автоматическое обнаружение порезки лимитов БК
Переключение на резервные аккаунты
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger


class LimitStatus(Enum):
    """Статус лимитов аккаунта"""
    NORMAL = "normal"  # Лимиты в порядке
    WARNING = "warning"  # Первые признаки порезки
    REDUCED = "reduced"  # Лимиты порезаны
    CRITICAL = "critical"  # Почти заблокирован
    BLOCKED = "blocked"  # Заблокирован


@dataclass
class LimitHistory:
    """История изменений лимитов"""
    account_id: str
    bookmaker: str
    timestamp: datetime
    old_limit: float
    new_limit: float
    change_percent: float
    reason: str = ""  # Причина если известна


@dataclass
class AccountLimits:
    """Текущие лимиты аккаунта"""
    account_id: str
    bookmaker: str
    
    # Текущие лимиты
    max_stake: float = 100000.0  # Макс. ставка
    max_winnings: float = 500000.0  # Макс. выигрыш
    max_daily_stake: float = 200000.0  # Макс. за день
    
    # История
    history: List[LimitHistory] = field(default_factory=list)
    
    # Статус
    status: LimitStatus = LimitStatus.NORMAL
    last_check: Optional[datetime] = None
    warning_count: int = 0
    
    @property
    def is_reduced(self) -> bool:
        return self.status in [LimitStatus.REDUCED, LimitStatus.CRITICAL, LimitStatus.BLOCKED]
    
    @property
    def reduction_percent(self) -> float:
        if not self.history:
            return 0.0
        first_limit = self.history[0].old_limit if self.history else self.max_stake
        last_limit = self.history[-1].new_limit if self.history else self.max_stake
        return ((first_limit - last_limit) / first_limit) * 100 if first_limit > 0 else 0


class SmartLimitDetector:
    """
    Умный детектор порезки лимитов
    """
    
    # Пороги детекции
    WARNING_THRESHOLD = 0.3  # 30% снижение — предупреждение
    CRITICAL_THRESHOLD = 0.7  # 70% снижение — критично
    
    # Частота проверок
    CHECK_INTERVAL_HOURS = 6  # Проверка каждые 6 часов
    
    def __init__(self):
        self.accounts: Dict[str, AccountLimits] = {}
        self.alerts: List[Dict[str, Any]] = []
        self._check_task: Optional[asyncio.Task] = None
    
    def register_account(
        self,
        account_id: str,
        bookmaker: str,
        initial_limit: float = 100000.0
    ):
        """Регистрация аккаунта для мониторинга"""
        self.accounts[account_id] = AccountLimits(
            account_id=account_id,
            bookmaker=bookmaker,
            max_stake=initial_limit
        )
        logger.info(f"📊 Аккаунт {account_id} зарегистрирован для мониторинга лимитов")
    
    def update_limit(
        self,
        account_id: str,
        new_limit: float,
        reason: str = ""
    ):
        """Обновление лимита (после проверки)"""
        account = self.accounts.get(account_id)
        
        if not account:
            return
        
        old_limit = account.max_stake
        
        # Если лимит изменился
        if new_limit != old_limit and new_limit < old_limit:
            change_percent = ((old_limit - new_limit) / old_limit) * 100
            
            # Запись в историю
            history = LimitHistory(
                account_id=account_id,
                bookmaker=account.bookmaker,
                timestamp=datetime.utcnow(),
                old_limit=old_limit,
                new_limit=new_limit,
                change_percent=change_percent,
                reason=reason
            )
            account.history.append(history)
            
            # Обновление статуса
            self._update_status(account, change_percent)
            
            # Создание алерта
            self._create_alert(account, change_percent)
            
            logger.warning(
                f"⚠️ Лимит {account_id} снижен: {old_limit}₽ → {new_limit}₽ ({change_percent:.1f}%) "
                f"Статус: {account.status.value}"
            )
        
        account.max_stake = new_limit
        account.last_check = datetime.utcnow()
    
    def _update_status(self, account: AccountLimits, change_percent: float):
        """Обновление статуса аккаунта"""
        total_reduction = account.reduction_percent
        
        if total_reduction >= 90:
            account.status = LimitStatus.BLOCKED
        elif total_reduction >= self.CRITICAL_THRESHOLD * 100:
            account.status = LimitStatus.CRITICAL
        elif total_reduction >= self.WARNING_THRESHOLD * 100:
            account.status = LimitStatus.REDUCED
        elif change_percent > 0:
            account.status = LimitStatus.WARNING
            account.warning_count += 1
        else:
            account.status = LimitStatus.NORMAL
    
    def _create_alert(self, account: AccountLimits, change_percent: float):
        """Создание алерта о порезке"""
        alert = {
            "timestamp": datetime.utcnow(),
            "account_id": account.account_id,
            "bookmaker": account.bookmaker,
            "type": "limit_reduced",
            "change_percent": change_percent,
            "old_limit": account.history[-2].new_limit if len(account.history) > 1 else account.history[0].old_limit,
            "new_limit": account.history[-1].new_limit,
            "status": account.status.value,
            "action_required": self._get_action_required(account)
        }
        
        self.alerts.append(alert)
        
        # Храним только последние 100 алертов
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
    
    def _get_action_required(self, account: AccountLimits) -> str:
        """Рекомендуемое действие"""
        if account.status == LimitStatus.BLOCKED:
            return "🔴 АККАУНТ ЗАБЛОКИРОВАН — создай новый"
        elif account.status == LimitStatus.CRITICAL:
            return "🔴 СРОЧНО ВЫВЕДИ ДЕНЬГИ — аккаунт умрет скоро"
        elif account.status == LimitStatus.REDUCED:
            return "🟡 ПЕРЕКЛЮЧИСЬ НА РЕЗЕРВНЫЙ АККАУНТ"
        elif account.status == LimitStatus.WARNING:
            return "🟡 ВНИМАНИЕ — возможны проблемы"
        else:
            return "✅ Всё в порядке"
    
    def get_best_account(self, bookmaker: str) -> Optional[str]:
        """
        Получение лучшего аккаунта для БК
        
        Returns:
            account_id лучшего аккаунта или None
        """
        candidates = [
            acc for acc in self.accounts.values()
            if acc.bookmaker == bookmaker and not acc.is_reduced
        ]
        
        if not candidates:
            return None
        
        # Выбор аккаунта с наибольшим лимитом
        best = max(candidates, key=lambda x: x.max_stake)
        return best.account_id
    
    def get_reduced_accounts(self) -> List[Dict[str, Any]]:
        """Список аккаунтов с порезанными лимитами"""
        return [
            {
                "account_id": acc.account_id,
                "bookmaker": acc.bookmaker,
                "status": acc.status.value,
                "max_stake": acc.max_stake,
                "reduction_percent": acc.reduction_percent,
                "action": self._get_action_required(acc)
            }
            for acc in self.accounts.values()
            if acc.is_reduced
        ]
    
    def get_account_health(self, account_id: str) -> Dict[str, Any]:
        """Отчет по здоровью аккаунта"""
        account = self.accounts.get(account_id)
        
        if not account:
            return {"error": "Аккаунт не найден"}
        
        return {
            "account_id": account.account_id,
            "bookmaker": account.bookmaker,
            "status": account.status.value,
            "max_stake": account.max_stake,
            "reduction_percent": account.reduction_percent,
            "warning_count": account.warning_count,
            "last_check": account.last_check.isoformat() if account.last_check else None,
            "history": [
                {
                    "timestamp": h.timestamp.isoformat(),
                    "old_limit": h.old_limit,
                    "new_limit": h.new_limit,
                    "change_percent": h.change_percent
                }
                for h in account.history[-5:]  # Последние 5 изменений
            ],
            "recommendation": self._get_action_required(account)
        }
    
    def start_auto_monitoring(self, check_func: callable):
        """Запуск автоматического мониторинга"""
        async def monitor_loop():
            while True:
                await self._check_all_accounts(check_func)
                await asyncio.sleep(self.CHECK_INTERVAL_HOURS * 3600)
        
        self._check_task = asyncio.create_task(monitor_loop())
        logger.info(f"🔄 Запущен авто-мониторинг лимитов (каждые {self.CHECK_INTERVAL_HOURS}ч)")
    
    async def _check_all_accounts(self, check_func: callable):
        """Проверка всех аккаунтов"""
        for account in self.accounts.values():
            try:
                # Запрос текущего лимита через БК API
                current_limit = await check_func(account.account_id, account.bookmaker)
                self.update_limit(account.account_id, current_limit)
            except Exception as e:
                logger.error(f"Ошибка проверки лимита {account.account_id}: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика по лимитам"""
        total = len(self.accounts)
        normal = sum(1 for acc in self.accounts.values() if acc.status == LimitStatus.NORMAL)
        warning = sum(1 for acc in self.accounts.values() if acc.status == LimitStatus.WARNING)
        reduced = sum(1 for acc in self.accounts.values() if acc.status == LimitStatus.REDUCED)
        critical = sum(1 for acc in self.accounts.values() if acc.status == LimitStatus.CRITICAL)
        blocked = sum(1 for acc in self.accounts.values() if acc.status == LimitStatus.BLOCKED)
        
        return {
            "total_accounts": total,
            "healthy": normal,
            "warning": warning,
            "reduced": reduced,
            "critical": critical,
            "blocked": blocked,
            "health_percent": (normal / total * 100) if total > 0 else 0
        }


# Глобальный детектор
limit_detector = SmartLimitDetector()
