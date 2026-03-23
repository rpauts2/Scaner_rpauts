"""
Bonus Hunter Module
Сканер и менеджер фрибетов и бонусов БК
"""
import asyncio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger


@dataclass
class Bonus:
    """Бонус/фрибет"""
    id: str
    bookmaker: str
    account_id: str
    
    # Тип бонуса
    bonus_type: str  # welcome, deposit, freebet, cashback, risk_free
    
    # Параметры
    amount: float  # Сумма бонуса
    currency: str = "RUB"
    
    # Отыгрыш
    wagering_requirement: float  # x5 = 5x вейджер
    wagering_deadline: Optional[datetime]  # Дедлайн отыгрыша
    min_odds: float = 1.5  # Мин. кэф для отыгрыша
    
    # Статус
    status: str = "active"  # active, wagering, completed, expired, forfeited
    activated_at: Optional[datetime] = None
    wagered_amount: float = 0.0
    withdrawn_amount: float = 0.0
    
    # Ограничения
    allowed_markets: List[str] = field(default_factory=lambda: ["1X2", "Total"])
    restricted_markets: List[str] = field(default_factory=lambda: ["Asian Handicap"])
    
    @property
    def is_expired(self) -> bool:
        if self.wagering_deadline:
            return datetime.utcnow() > self.wagering_deadline
        return False
    
    @property
    def wagering_progress(self) -> float:
        """Прогресс отыгрыша (0.0 - 1.0)"""
        required = self.amount * self.wagering_requirement
        if required == 0:
            return 1.0
        return min(1.0, self.wagered_amount / required)
    
    @property
    def expected_value(self) -> float:
        """Ожидаемая ценность бонуса"""
        # EV = (Bonus Amount * Win Probability) - (Stake * Loss Probability)
        # Для простоты: 70-80% от суммы бонуса
        return self.amount * 0.75


@dataclass
class BonusStrategy:
    """Стратегия отыгрыша бонуса"""
    bonus: Bonus
    
    # Рекомендации
    recommended_stake: float
    recommended_odds: float
    recommended_market: str
    
    # Расчеты
    expected_profit: float
    risk_level: str  # low, medium, high
    
    # План
    steps: List[Dict[str, Any]] = field(default_factory=list)


class BonusDatabase:
    """
    База данных бонусов
    """
    
    # Известные бонусы БК
    KNOWN_BONUSES = {
        "marathon": [
            {
                "name": "Приветственный бонус",
                "type": "welcome",
                "amount": 10000,
                "wagering": 5.0,
                "min_odds": 1.5,
                "deadline_days": 30
            },
            {
                "name": "Фрибет за установку приложения",
                "type": "freebet",
                "amount": 500,
                "wagering": 1.0,
                "min_odds": 1.3,
                "deadline_days": 7
            }
        ],
        "fonbet": [
            {
                "name": "Приветственный пакет",
                "type": "welcome",
                "amount": 15000,
                "wagering": 6.0,
                "min_odds": 1.6,
                "deadline_days": 30
            },
            {
                "name": "Фрибет в приложении",
                "type": "freebet",
                "amount": 300,
                "wagering": 1.0,
                "min_odds": 1.2,
                "deadline_days": 5
            }
        ],
        "pinnacle": [
            {
                "name": "Депозитный бонус",
                "type": "deposit",
                "amount_percent": 10,
                "max_amount": 5000,
                "wagering": 3.0,
                "min_odds": 1.4,
                "deadline_days": 14
            }
        ],
        "olimp": [
            {
                "name": "Приветственный фрибет",
                "type": "freebet",
                "amount": 1000,
                "wagering": 1.0,
                "min_odds": 1.5,
                "deadline_days": 10
            }
        ]
    }
    
    @classmethod
    def get_available_bonuses(cls, bookmaker: str) -> List[Dict]:
        """Получение доступных бонусов для БК"""
        return cls.KNOWN_BONUSES.get(bookmaker, [])


class BonusHunter:
    """
    Охотник за бонусами
    Управление фрибетами и их отыгрыш
    """
    
    def __init__(self):
        self.active_bonuses: Dict[str, Bonus] = {}
        self.completed_bonuses: List[Bonus] = []
        self.bonus_db = BonusDatabase()
    
    def add_bonus(
        self,
        bookmaker: str,
        account_id: str,
        bonus_type: str,
        amount: float,
        wagering: float = 1.0,
        min_odds: float = 1.5,
        deadline_days: int = 30
    ) -> Bonus:
        """Добавление бонуса"""
        bonus_id = f"{bookmaker}_{account_id}_{bonus_type}_{datetime.utcnow().strftime('%Y%m%d')}"
        
        bonus = Bonus(
            id=bonus_id,
            bookmaker=bookmaker,
            account_id=account_id,
            bonus_type=bonus_type,
            amount=amount,
            wagering_requirement=wagering,
            min_odds=min_odds,
            wagering_deadline=datetime.utcnow() + timedelta(days=deadline_days),
            activated_at=datetime.utcnow()
        )
        
        self.active_bonuses[bonus_id] = bonus
        
        logger.info(
            f"🎁 Добавлен бонус: {bookmaker} {bonus_type} "
            f"{amount}₽ (вейджер {wagering}x)"
        )
        
        return bonus
    
    def create_bonus_strategy(self, bonus: Bonus) -> BonusStrategy:
        """Создание стратегии отыгрыша"""
        
        # Расчет оптимальной ставки
        if bonus.bonus_type == "freebet":
            # Для фрибета: ставим всю сумму на высокий кэф
            recommended_stake = bonus.amount
            recommended_odds = max(bonus.min_odds, 3.0)  # Выше кэф для фрибета
            expected_profit = bonus.amount * 0.6  # 60% от суммы
            risk_level = "low"
        
        elif bonus.bonus_type == "welcome":
            # Приветственный: отыгрываем постепенно
            recommended_stake = bonus.amount / bonus.wagering_requirement
            recommended_odds = bonus.min_odds + 0.2  # Чуть выше минимума
            expected_profit = bonus.amount * 0.4  # 40% после отыгрыша
            risk_level = "medium"
        
        else:
            # Депозитный и другие
            recommended_stake = bonus.amount / 5
            recommended_odds = bonus.min_odds
            expected_profit = bonus.amount * 0.5
            risk_level = "low"
        
        # Создание пошагового плана
        steps = []
        required_turnover = bonus.amount * bonus.wagering_requirement
        
        step_num = 1
        remaining = required_turnover
        
        while remaining > 0:
            step_stake = min(recommended_stake, remaining / recommended_odds)
            
            steps.append({
                "step": step_num,
                "stake": step_stake,
                "min_odds": recommended_odds,
                "market": "1X2",  # Самый безопасный
                "description": f"Ставка {step_stake:.0f}₽ на кэф {recommended_odds:.2f}"
            })
            
            remaining -= step_stake * recommended_odds
            step_num += 1
        
        return BonusStrategy(
            bonus=bonus,
            recommended_stake=recommended_stake,
            recommended_odds=recommended_odds,
            recommended_market="1X2",
            expected_profit=expected_profit,
            risk_level=risk_level,
            steps=steps
        )
    
    async def place_bonus_bet(
        self,
        bonus: Bonus,
        event_id: str,
        market: str,
        selection: str,
        odds: float,
        stake: float
    ) -> bool:
        """Размещение ставки для отыгрыша бонуса"""
        
        # Проверка соответствия требованиям
        if odds < bonus.min_odds:
            logger.error(f"❌ Кэф {odds} ниже минимума {bonus.min_odds}")
            return False
        
        if market in bonus.restricted_markets:
            logger.error(f"❌ Рынок {market} запрещен для бонуса")
            return False
        
        # Размещение ставки (здесь должна быть интеграция с БК)
        logger.info(
            f"🎯 Отгрыш бонуса: {bonus.id} | "
            f"Ставка {stake}₽ на {selection} @ {odds:.2f}"
        )
        
        # Обновление прогресса
        bonus.wagered_amount += stake * odds
        
        # Проверка завершения
        if bonus.wagering_progress >= 1.0:
            bonus.status = "completed"
            logger.info(f"✅ Бонус {bonus.id} отыгран!")
            
            self.completed_bonuses.append(bonus)
            del self.active_bonuses[bonus.id]
        
        return True
    
    def get_bonus_report(self) -> Dict[str, Any]:
        """Отчет по бонусам"""
        total_amount = sum(b.amount for b in self.active_bonuses.values())
        total_wagered = sum(b.wagered_amount for b in self.active_bonuses.values())
        total_withdrawn = sum(b.withdrawn_amount for b in self.completed_bonuses)
        
        expiring_soon = [
            b for b in self.active_bonuses.values()
            if b.wagering_deadline and (b.wagering_deadline - datetime.utcnow()).days <= 3
        ]
        
        return {
            "active_count": len(self.active_bonuses),
            "completed_count": len(self.completed_bonuses),
            "total_amount": total_amount,
            "total_wagered": total_wagered,
            "total_withdrawn": total_withdrawn,
            "expected_value": sum(b.expected_value for b in self.active_bonuses.values()),
            "expiring_soon": len(expiring_soon),
            "expiring_bonuses": [
                {
                    "id": b.id,
                    "bookmaker": b.bookmaker,
                    "amount": b.amount,
                    "deadline": b.wagering_deadline.isoformat(),
                    "progress": b.wagering_progress
                }
                for b in expiring_soon
            ]
        }
    
    def get_optimal_bonuses_for_new_user(self) -> List[Dict[str, Any]]:
        """Рекомендации для нового пользователя"""
        recommendations = []
        
        for bookmaker, bonuses in self.bonus_db.KNOWN_BONUSES.items():
            for bonus in bonuses:
                if bonus["type"] == "welcome" or bonus["type"] == "freebet":
                    ev = bonus.get("amount", 0) * 0.75
                    recommendations.append({
                        "bookmaker": bookmaker,
                        "name": bonus["name"],
                        "type": bonus["type"],
                        "amount": bonus.get("amount"),
                        "ev": ev,
                        "wagering": bonus.get("wagering", 1.0),
                        "difficulty": "easy" if bonus.get("wagering", 1.0) <= 3 else "medium"
                    })
        
        # Сортировка по EV
        recommendations.sort(key=lambda x: x["ev"], reverse=True)
        
        return recommendations[:10]


class BonusModeController:
    """
    Контроллер режима «Охотник за бонусами»
    """
    
    def __init__(self):
        self.hunter = BonusHunter()
        self.is_bonus_mode = False
        self.target_user_id: Optional[str] = None
    
    def start_bonus_mode(self, user_id: str):
        """Запуск режима охоты за бонусами"""
        self.is_bonus_mode = True
        self.target_user_id = user_id
        
        logger.info(f"🎁 Запущен режим охоты за бонусами для пользователя {user_id}")
    
    def stop_bonus_mode(self):
        """Остановка режима"""
        self.is_bonus_mode = False
        self.target_user_id = None
        
        logger.info("🛑 Режим охоты за бонусами остановлен")
    
    async def scan_available_bonuses(self) -> List[Dict]:
        """Сканирование доступных бонусов"""
        return self.hunter.get_optimal_bonuses_for_new_user()
    
    async def activate_bonus(
        self,
        bookmaker: str,
        bonus_type: str,
        amount: float
    ) -> Bonus:
        """Активация бонуса"""
        if not self.target_user_id:
            raise ValueError("Пользователь не выбран")
        
        bonus = self.hunter.add_bonus(
            bookmaker=bookmaker,
            account_id=self.target_user_id,
            bonus_type=bonus_type,
            amount=amount
        )
        
        return bonus
    
    def get_bonus_strategies(self) -> List[Dict]:
        """Получение стратегий для активных бонусов"""
        strategies = []
        
        for bonus in self.hunter.active_bonuses.values():
            strategy = self.hunter.create_bonus_strategy(bonus)
            
            strategies.append({
                "bonus_id": bonus.id,
                "bookmaker": bonus.bookmaker,
                "amount": bonus.amount,
                "wagering_required": bonus.amount * bonus.wagering_requirement,
                "wagering_progress": bonus.wagering_progress,
                "recommended_stake": strategy.recommended_stake,
                "recommended_odds": strategy.recommended_odds,
                "expected_profit": strategy.expected_profit,
                "steps": strategy.steps
            })
        
        return strategies
    
    def get_report(self) -> Dict[str, Any]:
        """Отчет режима"""
        return {
            "is_bonus_mode": self.is_bonus_mode,
            "target_user": self.target_user_id,
            "hunter_report": self.hunter.get_bonus_report(),
            "strategies": self.get_bonus_strategies()
        }


# Глобальный контроллер
bonus_mode_controller = BonusModeController()
