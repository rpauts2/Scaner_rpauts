"""
Smart Bankroll Manager
Динамическое управление банком с критерием Келли
"""
import math
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger
import json


@dataclass
class BookmakerBank:
    """Банк конкретной БК"""
    bookmaker: str
    balance: float  # Текущий баланс
    initial_balance: float  # Начальный баланс
    currency: str = "RUB"
    
    # Статистика
    total_staked: float = 0.0
    total_won: float = 0.0
    total_lost: float = 0.0
    bets_count: int = 0
    won_bets: int = 0
    lost_bets: int = 0
    
    # Last update
    last_bet_time: Optional[datetime] = None
    last_deposit: Optional[datetime] = None
    last_withdrawal: Optional[datetime] = None
    
    @property
    def profit(self) -> float:
        """Чистая прибыль"""
        return self.balance - self.initial_balance
    
    @property
    def roi(self) -> float:
        """ROI в процентах"""
        if self.total_staked == 0:
            return 0.0
        return ((self.total_won - self.total_lost) / self.total_staked) * 100
    
    @property
    def win_rate(self) -> float:
        """Процент побед"""
        if self.bets_count == 0:
            return 0.0
        return self.won_bets / self.bets_count
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "bookmaker": self.bookmaker,
            "balance": self.balance,
            "initial_balance": self.initial_balance,
            "currency": self.currency,
            "profit": self.profit,
            "roi": self.roi,
            "win_rate": self.win_rate,
            "total_staked": self.total_staked,
            "bets_count": self.bets_count
        }


@dataclass
class KellyConfig:
    """Настройки критерия Келли"""
    # Коэффициент для дробного Келли (0.5 = Half-Kelly, 0.25 = Quarter-Kelly)
    kelly_fraction: float = 0.25
    
    # Минимальная ставка (абсолютное значение)
    min_stake: float = 100.0
    
    # Максимальная ставка (процент от банка)
    max_stake_percent: float = 10.0
    
    # Минимальный edge (преимущество) для ставки
    min_edge: float = 1.0  # процент
    
    # Автоматическая ребалансировка
    auto_rebalance: bool = True
    rebalance_threshold: float = 20.0  # процент дисбаланса


class SmartBankrollManager:
    """
    Умный менеджер банка с критерием Келли
    """
    
    def __init__(self, config: KellyConfig):
        self.config = config
        self.banks: Dict[str, BookmakerBank] = {}
        self.total_bankroll: float = 0.0
        
        # История операций
        self.transactions: List[Dict[str, Any]] = []
        
        # Алерты
        self.alerts: List[Dict[str, Any]] = []
    
    def add_bookmaker(
        self,
        bookmaker: str,
        initial_balance: float,
        currency: str = "RUB"
    ) -> BookmakerBank:
        """Добавление БК с начальным балансом"""
        bank = BookmakerBank(
            bookmaker=bookmaker,
            balance=initial_balance,
            initial_balance=initial_balance,
            currency=currency
        )
        self.banks[bookmaker] = bank
        self._recalculate_total()
        
        logger.info(f"Добавлена БК {bookmaker}: {initial_balance} {currency}")
        return bank
    
    def update_balance(
        self,
        bookmaker: str,
        new_balance: float,
        reason: str = "manual"
    ):
        """Обновление баланса (после депозита/вывода)"""
        bank = self.banks.get(bookmaker)
        if not bank:
            logger.warning(f"БК {bookmaker} не найдена")
            return
        
        old_balance = bank.balance
        bank.balance = new_balance
        
        # Запись транзакции
        self._add_transaction(
            bookmaker=bookmaker,
            type=reason,
            amount=new_balance - old_balance,
            balance_after=new_balance
        )
        
        self._recalculate_total()
        logger.info(f"Баланс {bookmaker} обновлен: {old_balance} → {new_balance} ({reason})")
    
    def deposit(self, bookmaker: str, amount: float):
        """Депозит"""
        bank = self.banks.get(bookmaker)
        if not bank:
            logger.error(f"БК {bookmaker} не найдена")
            return
        
        bank.balance += amount
        bank.last_deposit = datetime.utcnow()
        
        self._add_transaction(
            bookmaker=bookmaker,
            type="deposit",
            amount=amount,
            balance_after=bank.balance
        )
        
        self._recalculate_total()
        logger.info(f"Депозит в {bookmaker}: +{amount}")
    
    def withdraw(self, bookmaker: str, amount: float):
        """Вывод"""
        bank = self.banks.get(bookmaker)
        if not bank:
            logger.error(f"БК {bookmaker} не найдена")
            return
        
        if bank.balance < amount:
            logger.error(f"Недостаточно средств в {bookmaker}")
            self._add_alert(
                "withdraw_error",
                f"Недостаточно средств в {bookmaker}: {bank.balance} < {amount}"
            )
            return
        
        bank.balance -= amount
        bank.last_withdrawal = datetime.utcnow()
        
        self._add_transaction(
            bookmaker=bookmaker,
            type="withdrawal",
            amount=-amount,
            balance_after=bank.balance
        )
        
        self._recalculate_total()
        logger.info(f"Вывод из {bookmaker}: -{amount}")
    
    def calculate_kelly_stake(
        self,
        bookmaker: str,
        odds: float,
        win_probability: float
    ) -> float:
        """
        Расчет ставки по критерию Келли
        
        Формула: f = (bp - q) / b
        где:
            f = процент банка для ставки
            b = (odds - 1) — коэффициент в десятичном формате минус 1
            p = вероятность победы
            q = (1 - p) — вероятность проигрыша
        
        Args:
            bookmaker: БК
            odds: Коэффициент
            win_probability: Вероятность победы (0.0 - 1.0)
        
        Returns:
            Рекомендуемая сумма ставки
        """
        bank = self.banks.get(bookmaker)
        if not bank:
            logger.warning(f"БК {bookmaker} не найдена")
            return 0.0
        
        # Проверка минимального edge
        edge = (odds * win_probability - 1) * 100
        if edge < self.config.min_edge:
            logger.debug(f"Edge слишком мал: {edge:.2f}% < {self.config.min_edge}%")
            return 0.0
        
        # Критерий Келли
        b = odds - 1
        p = win_probability
        q = 1 - p
        
        # Полная формула Келли
        kelly_percent = (b * p - q) / b if b > 0 else 0
        
        # Применяем дробный Келли
        kelly_percent *= self.config.kelly_fraction
        
        # Конвертация в процент
        kelly_percent = max(0, kelly_percent * 100)
        
        # Ограничение максимумом
        kelly_percent = min(kelly_percent, self.config.max_stake_percent)
        
        # Расчет суммы
        stake = bank.balance * (kelly_percent / 100)
        
        # Ограничение минимумом
        stake = max(stake, self.config.min_stake)
        
        # Проверка доступности
        if stake > bank.balance:
            logger.warning(f"Ставка {stake} превышает баланс {bank.balance}")
            stake = bank.balance * 0.95  # 95% от банка
        
        logger.debug(
            f"Kelly расчет: {bookmaker} odds={odds}, prob={win_probability:.2%}, "
            f"edge={edge:.2f}%, stake={stake:.2f}"
        )
        
        return stake
    
    def calculate_optimal_stakes(
        self,
        fork_odds: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """
        Расчет оптимальных ставок для вилки
        
        Args:
            fork_odds: Список ног вилки
            [
                {"bookmaker": "marathon", "odds": 2.85, "probability": 0.40},
                {"bookmaker": "pinnacle", "odds": 3.40, "probability": 0.35},
                ...
            ]
        
        Returns:
            Словарь {bookmaker: stake}
        """
        stakes = {}
        
        for leg in fork_odds:
            bookmaker = leg["bookmaker"]
            odds = leg["odds"]
            probability = leg.get("probability", 1 / odds)  # Если нет вероятности, используем implied
            
            stake = self.calculate_kelly_stake(bookmaker, odds, probability)
            
            if stake > 0:
                stakes[bookmaker] = stake
        
        return stakes
    
    def record_bet(
        self,
        bookmaker: str,
        stake: float,
        odds: float,
        won: bool = False,
        profit: float = 0.0
    ):
        """Запись результата ставки"""
        bank = self.banks.get(bookmaker)
        if not bank:
            logger.error(f"БК {bookmaker} не найдена")
            return
        
        # Обновление статистики
        bank.bets_count += 1
        bank.total_staked += stake
        bank.last_bet_time = datetime.utcnow()
        
        if won:
            bank.won_bets += 1
            bank.total_won += profit
            bank.balance += profit
        else:
            bank.lost_bets += 1
            bank.total_lost += stake
            bank.balance -= stake
        
        # Запись транзакции
        self._add_transaction(
            bookmaker=bookmaker,
            type="bet",
            amount=profit if won else -stake,
            balance_after=bank.balance,
            metadata={
                "stake": stake,
                "odds": odds,
                "won": won,
                "profit": profit
            }
        )
        
        self._recalculate_total()
        
        # Проверка на низкий баланс
        self._check_low_balance(bookmaker)
        
        logger.info(
            f"Ставка в {bookmaker}: {'выиграла' if won else 'проиграла'} "
            f"({stake} @ {odds})"
        )
    
    def _check_low_balance(self, bookmaker: str):
        """Проверка низкого баланса"""
        bank = self.banks.get(bookmaker)
        if not bank:
            return
        
        # Если осталось меньше 20% от начального
        if bank.balance < bank.initial_balance * 0.2:
            self._add_alert(
                "low_balance",
                f"Низкий баланс в {bookmaker}: {bank.balance} (было {bank.initial_balance})"
            )
            logger.warning(f"⚠️ Низкий баланс в {bookmaker}: {bank.balance}")
    
    def _check_high_balance(self, bookmaker: str):
        """Проверка высокого баланса (пора выводить)"""
        bank = self.banks.get(bookmaker)
        if not bank:
            return
        
        # Если баланс больше 200% от начального
        if bank.balance > bank.initial_balance * 2:
            self._add_alert(
                "high_balance",
                f"Пора вывести из {bookmaker}: {bank.balance} (было {bank.initial_balance})"
            )
            logger.warning(f"💰 Пора вывести из {bookmaker}: {bank.balance}")
    
    def get_rebalance_recommendations(self) -> List[Dict[str, Any]]:
        """Рекомендации по ребалансировке"""
        recommendations = []
        
        if not self.config.auto_rebalance:
            return recommendations
        
        if len(self.banks) < 2:
            return recommendations
        
        # Расчет среднего баланса
        avg_balance = sum(b.balance for b in self.banks.values()) / len(self.banks)
        
        for bank in self.banks.values():
            deviation = ((bank.balance - avg_balance) / avg_balance) * 100
            
            if abs(deviation) > self.config.rebalance_threshold:
                if deviation > 0:
                    recommendations.append({
                        "type": "withdraw",
                        "bookmaker": bank.bookmaker,
                        "amount": bank.balance - avg_balance,
                        "reason": f"Дисбаланс +{deviation:.1f}%"
                    })
                else:
                    recommendations.append({
                        "type": "deposit",
                        "bookmaker": bank.bookmaker,
                        "amount": avg_balance - bank.balance,
                        "reason": f"Дисбаланс {deviation:.1f}%"
                    })
        
        return recommendations
    
    def _recalculate_total(self):
        """Пересчет общего банкролла"""
        self.total_bankroll = sum(b.balance for b in self.banks.values())
    
    def _add_transaction(
        self,
        bookmaker: str,
        type: str,
        amount: float,
        balance_after: float,
        metadata: Optional[Dict] = None
    ):
        """Добавление транзакции"""
        self.transactions.append({
            "timestamp": datetime.utcnow(),
            "bookmaker": bookmaker,
            "type": type,
            "amount": amount,
            "balance_after": balance_after,
            "metadata": metadata or {}
        })
        
        # Ограничение истории
        if len(self.transactions) > 10000:
            self.transactions = self.transactions[-5000:]
    
    def _add_alert(self, alert_type: str, message: str):
        """Добавление алерта"""
        self.alerts.append({
            "timestamp": datetime.utcnow(),
            "type": alert_type,
            "message": message
        })
        
        # Ограничение алертов
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-50:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Общая статистика"""
        total_profit = sum(b.profit for b in self.banks.values())
        total_staked = sum(b.total_staked for b in self.banks.values())
        total_bets = sum(b.bets_count for b in self.banks.values())
        total_won_bets = sum(b.won_bets for b in self.banks.values())
        
        return {
            "total_bankroll": self.total_bankroll,
            "total_profit": total_profit,
            "total_staked": total_staked,
            "overall_roi": (total_profit / total_staked * 100) if total_staked > 0 else 0,
            "total_bets": total_bets,
            "win_rate": (total_won_bets / total_bets * 100) if total_bets > 0 else 0,
            "bookmakers": {name: bank.to_dict() for name, bank in self.banks.items()},
            "alerts": self.alerts[-10:],  # Последние 10 алертов
            "rebalance_recommendations": self.get_rebalance_recommendations()
        }
    
    def export_to_json(self, filepath: str):
        """Экспорт в JSON"""
        data = {
            "total_bankroll": self.total_bankroll,
            "banks": {name: bank.to_dict() for name, bank in self.banks.items()},
            "transactions": [
                {**t, "timestamp": t["timestamp"].isoformat()}
                for t in self.transactions[-100:]
            ],
            "exported_at": datetime.utcnow().isoformat()
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Банкролл экспортирован в {filepath}")
    
    def import_from_json(self, filepath: str):
        """Импорт из JSON"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        for name, bank_data in data.get("banks", {}).items():
            bank = BookmakerBank(
                bookmaker=name,
                balance=bank_data["balance"],
                initial_balance=bank_data["initial_balance"],
                currency=bank_data.get("currency", "RUB")
            )
            bank.total_staked = bank_data.get("total_staked", 0)
            bank.total_won = bank_data.get("total_won", 0)
            bank.total_lost = bank_data.get("total_lost", 0)
            bank.bets_count = bank_data.get("bets_count", 0)
            bank.won_bets = bank_data.get("won_bets", 0)
            bank.lost_bets = bank_data.get("lost_bets", 0)
            
            self.banks[name] = bank
        
        self._recalculate_total()
        logger.info(f"Банкролл импортирован из {filepath}")


# Глобальный менеджер
bankroll_manager: Optional[SmartBankrollManager] = None
