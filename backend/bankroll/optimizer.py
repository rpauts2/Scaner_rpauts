"""
Cross-Bookmaker Bankroll Optimizer
Автоматическая оптимизация распределения средств между БК
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger


@dataclass
class BookmakerBalance:
    """Баланс конкретной БК"""
    bookmaker: str
    account_id: str
    balance: float
    currency: str = "RUB"
    
    # Активные бонусы
    active_bonuses: float = 0.0
    bonus_wagering_progress: float = 0.0  # 0.0 - 1.0
    
    # Ограничения
    min_balance_for_bets: float = 1000.0  # Мин. остаток для ставок
    target_balance: float = 10000.0  # Целевой баланс
    
    # Временные метки
    last_deposit: Optional[datetime] = None
    last_withdrawal: Optional[datetime] = None
    last_bet: Optional[datetime] = None
    
    @property
    def is_low(self) -> bool:
        return self.balance < self.min_balance_for_bets
    
    @property
    def is_high(self) -> bool:
        return self.balance > self.target_balance * 2
    
    @property
    def can_withdraw(self) -> bool:
        return self.balance > self.target_balance and self.bonus_wagering_progress >= 1.0


@dataclass
class RebalanceRecommendation:
    """Рекомендация по ребалансировке"""
    type: str  # "withdraw", "deposit", "transfer"
    from_bookmaker: str
    to_bookmaker: str
    amount: float
    reason: str
    priority: str  # "high", "medium", "low"
    deadline: Optional[datetime] = None  # Дедлайн если есть
    
    @property
    def urgency_score(self) -> int:
        """Срочность (1-10)"""
        if self.priority == "high":
            return 10
        elif self.priority == "medium":
            return 5
        else:
            return 2


class BankrollOptimizer:
    """
    Оптимизатор распределения банкролла между БК
    """
    
    def __init__(self):
        self.balances: Dict[str, BookmakerBalance] = {}
        self.recommendations: List[RebalanceRecommendation] = []
        self.history: List[Dict[str, Any]] = []
    
    def update_balance(
        self,
        bookmaker: str,
        account_id: str,
        balance: float,
        bonus_progress: float = 0.0
    ):
        """Обновление баланса БК"""
        self.balances[bookmaker] = BookmakerBalance(
            bookmaker=bookmaker,
            account_id=account_id,
            balance=balance,
            bonus_wagering_progress=bonus_progress
        )
        
        # Автоматическая генерация рекомендаций
        self._generate_recommendations()
    
    def _generate_recommendations(self):
        """Генерация рекомендаций по ребалансировке"""
        self.recommendations = []
        
        # Получение списков БК
        low_balance_bks = [
            bk for bk in self.balances.values()
            if bk.is_low and bk.bonus_wagering_progress < 1.0
        ]
        
        high_balance_bks = [
            bk for bk in self.balances.values()
            if bk.can_withdraw
        ]
        
        # 1. Рекомендации на вывод с БК с высоким балансом
        for bk in high_balance_bks:
            withdraw_amount = bk.balance - bk.target_balance
            
            if withdraw_amount > 5000:  # Мин. 5000₽ для вывода
                self.recommendations.append(RebalanceRecommendation(
                    type="withdraw",
                    from_bookmaker=bk.bookmaker,
                    to_bookmaker="",
                    amount=withdraw_amount,
                    reason=f"Баланс выше целевого ({bk.balance}₽ > {bk.target_balance}₽), бонус отыгран",
                    priority="medium"
                ))
        
        # 2. Рекомендации на пополнение БК с низким балансом
        for bk in low_balance_bks:
            deposit_amount = bk.target_balance - bk.balance
            
            if deposit_amount > 0:
                # Проверка: есть ли активный бонус
                if bk.active_bonuses > 0:
                    priority = "high"  # Срочно! Бонус сгорит
                    deadline = datetime.utcnow() + timedelta(days=3)
                else:
                    priority = "low"
                    deadline = None
                
                self.recommendations.append(RebalanceRecommendation(
                    type="deposit",
                    from_bookmaker="",
                    to_bookmaker=bk.bookmaker,
                    amount=deposit_amount,
                    reason=f"Низкий баланс ({bk.balance}₽ < {bk.min_balance_for_bets}₽), есть активный бонус" if bk.active_bonuses > 0 else f"Низкий баланс ({bk.balance}₽)",
                    priority=priority,
                    deadline=deadline
                ))
        
        # 3. Рекомендации на перевод (вывел с одной → закинул на другую)
        total_withdraw = sum(r.amount for r in self.recommendations if r.type == "withdraw")
        total_deposit_needed = sum(r.amount for r in self.recommendations if r.type == "deposit")
        
        if total_withdraw > 0 and total_deposit_needed > 0:
            # Можно перекинуть с одной на другую
            for withdraw_rec in [r for r in self.recommendations if r.type == "withdraw"]:
                for deposit_rec in [r for r in self.recommendations if r.type == "deposit"]:
                    transfer_amount = min(withdraw_rec.amount, deposit_rec.amount)
                    
                    if transfer_amount > 5000:
                        self.recommendations.append(RebalanceRecommendation(
                            type="transfer",
                            from_bookmaker=withdraw_rec.from_bookmaker,
                            to_bookmaker=deposit_rec.to_bookmaker,
                            amount=transfer_amount,
                            reason=f"Оптимизация: вывод с {withdraw_rec.from_bookmaker} → пополнение {deposit_rec.to_bookmaker}",
                            priority="high" if deposit_rec.priority == "high" else "medium",
                            deadline=deposit_rec.deadline
                        ))
        
        # Сортировка по приоритету
        self.recommendations.sort(
            key=lambda r: (r.urgency_score, -r.amount),
            reverse=True
        )
    
    def get_optimal_distribution(self) -> Dict[str, float]:
        """
        Расчет оптимального распределения средств
        
        Returns:
            {bookmaker: target_balance}
        """
        total_balance = sum(bk.balance for bk in self.balances.values())
        total_bonuses = sum(bk.active_bonuses for bk in self.balances.values())
        
        # Базовое распределение: поровну между всеми БК
        base_per_bk = total_balance / len(self.balances) if self.balances else 0
        
        distribution = {}
        
        for bk in self.balances.values():
            # Корректировка по активным бонусам
            if bk.active_bonuses > 0:
                # Нужно больше денег для отыгрыша
                target = bk.target_balance * 1.5
            elif bk.bonus_wagering_progress > 0.5:
                # Бонус почти отыгран — можно меньше
                target = bk.target_balance * 0.8
            else:
                target = bk.target_balance
            
            distribution[bk.bookmaker] = target
        
        return distribution
    
    def get_rebalance_plan(self) -> Dict[str, Any]:
        """Полный план ребалансировки"""
        optimal = self.get_optimal_distribution()
        
        current_total = sum(bk.balance for bk in self.balances.values())
        optimal_total = sum(optimal.values())
        
        return {
            "current_distribution": {
                bk.bookmaker: bk.balance
                for bk in self.balances.values()
            },
            "optimal_distribution": optimal,
            "total_balance": current_total,
            "recommendations": [
                {
                    "type": r.type,
                    "from": r.from_bookmaker,
                    "to": r.to_bookmaker,
                    "amount": r.amount,
                    "reason": r.reason,
                    "priority": r.priority,
                    "urgency": r.urgency_score,
                    "deadline": r.deadline.isoformat() if r.deadline else None
                }
                for r in self.recommendations
            ],
            "action_required": len([r for r in self.recommendations if r.priority == "high"]) > 0
        }
    
    def record_transaction(
        self,
        bookmaker: str,
        type: str,  # "deposit", "withdrawal", "bet", "win"
        amount: float,
        balance_after: float
    ):
        """Запись транзакции"""
        self.history.append({
            "timestamp": datetime.utcnow(),
            "bookmaker": bookmaker,
            "type": type,
            "amount": amount,
            "balance_after": balance_after
        })
        
        # Обновление баланса
        if bookmaker in self.balances:
            self.balances[bookmaker].balance = balance_after
            
            if type == "deposit":
                self.balances[bookmaker].last_deposit = datetime.utcnow()
            elif type == "withdrawal":
                self.balances[bookmaker].last_withdrawal = datetime.utcnow()
            elif type in ["bet", "win"]:
                self.balances[bookmaker].last_bet = datetime.utcnow()
        
        # Храним только последние 1000 транзакций
        if len(self.history) > 1000:
            self.history = self.history[-1000:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика по банкроллу"""
        if not self.balances:
            return {}
        
        total = sum(bk.balance for bk in self.balances.values())
        total_bonuses = sum(bk.active_bonuses for bk in self.balances.values())
        
        low_count = sum(1 for bk in self.balances.values() if bk.is_low)
        high_count = sum(1 for bk in self.balances.values() if bk.is_high)
        
        urgent_recs = len([r for r in self.recommendations if r.priority == "high"])
        
        return {
            "total_balance": total,
            "total_bonuses": total_bonuses,
            "bookmakers_count": len(self.balances),
            "low_balance_count": low_count,
            "high_balance_count": high_count,
            "urgent_recommendations": urgent_recs,
            "total_recommendations": len(self.recommendations),
            "transactions_count": len(self.history)
        }


# Глобальный оптимизатор
bankroll_optimizer = BankrollOptimizer()
