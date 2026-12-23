"""
Optimized Bonus System v5.0
Полная автоматизация и оптимизация отыгрыша бонусов
Объединяет лучшие практики из всех версий
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from loguru import logger
import random
from collections import defaultdict


class BonusType(Enum):
    """Типы бонусов"""
    WELCOME = "welcome"  # Приветственный
    DEPOSIT = "deposit"  # Депозитный
    FREEBET = "freebet"  # Фрибет
    CASHBACK = "cashback"  # Кэшбэк
    RISK_FREE = "risk_free"  # Безрисковая ставка
    NO_DEPOSIT = "no_deposit"  # Без депозита


class BetType(Enum):
    """Типы ставок для отыгрыша"""
    SINGLE = "single"  # Ординар
    EXPRESS_2 = "express_2"  # Экспресс из 2
    EXPRESS_3 = "express_3"  # Экспресс из 3
    EXPRESS_MULTI = "express_multi"  # Экспресс 3+
    ANY = "any"  # Любой тип


class WageringStatus(Enum):
    """Статус отыгрыша"""
    PENDING = "pending"  # Ожидает активации
    ACTIVE = "active"  # Активен, идет отыгрыш
    COMPLETED = "completed"  # Завершен
    EXPIRED = "expired"  # Истек срок
    FORFEITED = "forfeited"  # Отказ от бонуса


@dataclass
class BookmakerBonus:
    """Бонус букмекера с полными параметрами"""
    bookmaker: str
    bonus_type: BonusType
    name: str
    
    # Финансовые параметры
    bonus_percent: float  # Процент бонуса (1.0 = 100%)
    max_bonus_amount: float  # Максимальная сумма бонуса
    min_deposit: float  # Минимальный депозит
    
    # Условия отыгрыша
    wagering_multiplier: float  # Множитель вейджера (5.0 = 5x)
    wagering_base: str  # "bonus" или "deposit+bonus"
    min_odds: float  # Минимальный коэффициент
    allowed_bet_types: List[BetType]  # Разрешенные типы ставок
    
    # Ограничения
    deadline_days: int  # Срок отыгрыша в днях
    max_stake_percent: float = 0.20  # Макс. ставка % от банка
    restricted_markets: List[str] = field(default_factory=list)
    
    # Расчетные параметры
    ev_percent: float = 0.75  # Ожидаемая ценность (% от бонуса)
    difficulty: str = "medium"  # easy, medium, hard
    automation_score: float = 0.8  # Оценка автоматизации (0-1)
    
    @property
    def optimal_deposit(self) -> float:
        """Оптимальный депозит для макс. бонуса"""
        if self.bonus_percent > 0:
            return self.max_bonus_amount / self.bonus_percent
        return self.min_deposit
    
    @property
    def expected_value(self) -> float:
        """Ожидаемая ценность бонуса"""
        return self.max_bonus_amount * self.ev_percent
    
    @property
    def roi(self) -> float:
        """ROI бонуса (профит/депозит)"""
        if self.optimal_deposit > 0:
            return (self.expected_value / self.optimal_deposit) * 100
        return 0
    
    @property
    def required_turnover(self) -> float:
        """Необходимый оборот для отыгрыша"""
        if self.wagering_base == "bonus":
            return self.max_bonus_amount * self.wagering_multiplier
        else:  # deposit+bonus
            return (self.max_bonus_amount + self.optimal_deposit) * self.wagering_multiplier


@dataclass
class BonusSession:
    """Сессия отыгрыша бонуса"""
    id: str
    user_id: str
    bonus: BookmakerBonus
    
    # Статус
    status: WageringStatus = WageringStatus.PENDING
    activated_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
    # Финансы
    deposit_amount: float = 0
    bonus_amount: float = 0
    current_balance: float = 0
    
    # Прогресс отыгрыша
    wagered_amount: float = 0
    required_turnover: float = 0
    bets_placed: int = 0
    bets_won: int = 0
    
    # История
    bets_history: List[Dict[str, Any]] = field(default_factory=list)
    
    @property
    def wagering_progress(self) -> float:
        """Прогресс отыгрыша (0-1)"""
        if self.required_turnover == 0:
            return 1.0
        return min(1.0, self.wagered_amount / self.required_turnover)
    
    @property
    def remaining_turnover(self) -> float:
        """Оставшийся оборот"""
        return max(0, self.required_turnover - self.wagered_amount)
    
    @property
    def days_remaining(self) -> int:
        """Оставшиеся дни"""
        if self.expires_at:
            delta = self.expires_at - datetime.utcnow()
            return max(0, delta.days)
        return self.bonus.deadline_days
    
    @property
    def is_expiring_soon(self) -> bool:
        """Истекает ли скоро (менее 3 дней)"""
        return self.days_remaining <= 3
    
    @property
    def win_rate(self) -> float:
        """Процент выигрышных ставок"""
        if self.bets_placed == 0:
            return 0
        return (self.bets_won / self.bets_placed) * 100
    
    @property
    def estimated_profit(self) -> float:
        """Ожидаемая профит после отыгрыша"""
        # Базовый профит от бонуса
        base_profit = self.bonus_amount * self.bonus.ev_percent
        
        # Корректировка на прогресс
        progress_multiplier = self.wagering_progress
        
        # Корректировка на винрейт
        win_rate_multiplier = self.win_rate / 50 if self.win_rate > 0 else 1
        
        return base_profit * progress_multiplier * win_rate_multiplier


class BonusDatabase:
    """
    Оптимизированная база данных бонусов
    Все БК с лучшими условиями
    """
    
    BONUSES = {
        # ТIER 1: Лучшие бонусы (высокий EV, легкий отыгрыш)
        "olimp": BookmakerBonus(
            bookmaker="olimp",
            bonus_type=BonusType.WELCOME,
            name="Приветственный фрибет 100%",
            bonus_percent=1.0,
            max_bonus_amount=20000,
            min_deposit=500,
            wagering_multiplier=1.0,  # 1x - лучшие условия!
            wagering_base="bonus",
            min_odds=1.5,
            allowed_bet_types=[BetType.SINGLE],
            deadline_days=10,
            ev_percent=0.85,
            difficulty="easy",
            automation_score=0.95
        ),
        
        "vkbet": BookmakerBonus(
            bookmaker="vkbet",
            bonus_type=BonusType.FREEBET,
            name="Фрибет за регистрацию",
            bonus_percent=1.0,
            max_bonus_amount=5000,
            min_deposit=500,
            wagering_multiplier=1.0,
            wagering_base="bonus",
            min_odds=1.5,
            allowed_bet_types=[BetType.SINGLE],
            deadline_days=7,
            ev_percent=0.90,
            difficulty="easy",
            automation_score=0.90
        ),
        
        # ТIER 2: Хорошие бонусы
        "pinnacle": BookmakerBonus(
            bookmaker="pinnacle",
            bonus_type=BonusType.DEPOSIT,
            name="Депозитный бонус 10%",
            bonus_percent=0.10,
            max_bonus_amount=5000,
            min_deposit=5000,
            wagering_multiplier=3.0,
            wagering_base="deposit+bonus",
            min_odds=1.4,
            allowed_bet_types=[BetType.ANY],
            deadline_days=14,
            ev_percent=0.80,
            difficulty="medium",
            automation_score=0.85
        ),
        
        "betboom": BookmakerBonus(
            bookmaker="betboom",
            bonus_type=BonusType.WELCOME,
            name="Приветственный 100%",
            bonus_percent=1.0,
            max_bonus_amount=15000,
            min_deposit=1000,
            wagering_multiplier=4.0,
            wagering_base="bonus",
            min_odds=1.5,
            allowed_bet_types=[BetType.EXPRESS_2],
            deadline_days=30,
            ev_percent=0.75,
            difficulty="medium",
            automation_score=0.80
        ),
        
        # ТIER 3: Стандартные бонусы
        "marathon": BookmakerBonus(
            bookmaker="marathon",
            bonus_type=BonusType.WELCOME,
            name="Приветственный 100%",
            bonus_percent=1.0,
            max_bonus_amount=10000,
            min_deposit=1000,
            wagering_multiplier=5.0,
            wagering_base="bonus",
            min_odds=1.5,
            allowed_bet_types=[BetType.EXPRESS_2],
            deadline_days=30,
            ev_percent=0.75,
            difficulty="medium",
            automation_score=0.75
        ),
        
        "fonbet": BookmakerBonus(
            bookmaker="fonbet",
            bonus_type=BonusType.WELCOME,
            name="Приветственный пакет",
            bonus_percent=1.0,
            max_bonus_amount=15000,
            min_deposit=500,
            wagering_multiplier=6.0,
            wagering_base="deposit+bonus",
            min_odds=1.6,
            allowed_bet_types=[BetType.EXPRESS_2, BetType.EXPRESS_3],
            deadline_days=30,
            ev_percent=0.70,
            difficulty="medium",
            automation_score=0.70
        ),
        
        "betwinner": BookmakerBonus(
            bookmaker="betwinner",
            bonus_type=BonusType.WELCOME,
            name="Приветственный 100%",
            bonus_percent=1.0,
            max_bonus_amount=15000,
            min_deposit=100,
            wagering_multiplier=5.0,
            wagering_base="bonus",
            min_odds=1.4,
            allowed_bet_types=[BetType.EXPRESS_3],
            deadline_days=30,
            ev_percent=0.65,
            difficulty="medium",
            automation_score=0.75
        ),
        
        "1xbet": BookmakerBonus(
            bookmaker="1xbet",
            bonus_type=BonusType.WELCOME,
            name="Приветственный 200%",
            bonus_percent=2.0,
            max_bonus_amount=20000,
            min_deposit=100,
            wagering_multiplier=5.0,
            wagering_base="bonus",
            min_odds=1.4,
            allowed_bet_types=[BetType.EXPRESS_3],
            deadline_days=30,
            ev_percent=0.60,
            difficulty="hard",
            automation_score=0.65
        ),
    }
    
    @classmethod
    def get_bonus(cls, bookmaker: str) -> Optional[BookmakerBonus]:
        """Получение бонуса по букмекеру"""
        return cls.BONUSES.get(bookmaker)
    
    @classmethod
    def get_all_bonuses(cls) -> Dict[str, BookmakerBonus]:
        """Получение всех бонусов"""
        return cls.BONUSES
    
    @classmethod
    def get_best_bonuses(cls, limit: int = 10) -> List[BookmakerBonus]:
        """Получение лучших бонусов по EV"""
        bonuses = list(cls.BONUSES.values())
        bonuses.sort(key=lambda b: b.expected_value, reverse=True)
        return bonuses[:limit]
    
    @classmethod
    def get_easy_bonuses(cls) -> List[BookmakerBonus]:
        """Получение легких бонусов (простой отыгрыш)"""
        return [b for b in cls.BONUSES.values() if b.difficulty == "easy"]
    
    @classmethod
    def get_automatable_bonuses(cls, min_score: float = 0.7) -> List[BookmakerBonus]:
        """Получение бонусов с хорошей автоматизацией"""
        return [b for b in cls.BONUSES.values() if b.automation_score >= min_score]


class BonusOptimizer:
    """
    Оптимизатор бонусов
    Рассчитывает оптимальный план для максимального профита
    """
    
    def __init__(self):
        self.db = BonusDatabase()
    
    def calculate_optimal_plan(
        self,
        total_budget: float,
        existing_balances: Dict[str, float] = None,
        risk_level: str = "medium"  # low, medium, high
    ) -> Dict[str, Any]:
        """
        Расчет оптимального плана отыгрыша
        
        Args:
            total_budget: Общий доступный бюджет
            existing_balances: Текущие балансы по БК
            risk_level: Уровень риска (low/medium/high)
        
        Returns:
            Оптимальный план с расчетами
        """
        existing_balances = existing_balances or {}
        
        # Получение всех бонусов
        all_bonuses = self.db.get_all_bonuses()
        
        # Фильтрация по уровню риска
        if risk_level == "low":
            bonuses = [b for b in all_bonuses.values() if b.difficulty == "easy"]
        elif risk_level == "high":
            bonuses = list(all_bonuses.values())
        else:  # medium
            bonuses = [b for b in all_bonuses.values() if b.difficulty != "hard"]
        
        # Сортировка по ROI
        bonuses.sort(key=lambda b: b.roi, reverse=True)
        
        # Расчет плана
        plan = {
            "total_budget": total_budget,
            "risk_level": risk_level,
            "bookmakers": [],
            "total_deposit_needed": 0,
            "total_bonus": 0,
            "total_ev": 0,
            "remaining_budget": total_budget
        }
        
        for bonus in bonuses:
            # Проверка текущего баланса
            current_balance = existing_balances.get(bonus.bookmaker, 0)
            
            # Расчет необходимого депозита
            needed_deposit = max(0, bonus.optimal_deposit - current_balance)
            
            # Проверка бюджета
            if needed_deposit <= plan["remaining_budget"]:
                plan["bookmakers"].append({
                    "bookmaker": bonus.bookmaker,
                    "bonus_name": bonus.name,
                    "bonus_type": bonus.bonus_type.value,
                    "max_bonus": bonus.max_bonus_amount,
                    "optimal_deposit": bonus.optimal_deposit,
                    "current_balance": current_balance,
                    "needed_deposit": needed_deposit,
                    "expected_value": bonus.expected_value,
                    "roi": bonus.roi,
                    "wagering_multiplier": bonus.wagering_multiplier,
                    "difficulty": bonus.difficulty,
                    "automation_score": bonus.automation_score,
                    "priority": "high" if bonus.roi > 50 else "medium"
                })
                
                plan["total_deposit_needed"] += needed_deposit
                plan["total_bonus"] += bonus.max_bonus_amount
                plan["total_ev"] += bonus.expected_value
                plan["remaining_budget"] -= needed_deposit
        
        # Расчет общего ROI
        if plan["total_deposit_needed"] > 0:
            plan["total_roi"] = (plan["total_ev"] / plan["total_deposit_needed"]) * 100
        else:
            plan["total_roi"] = 0
        
        return plan
    
    def get_quick_recommendations(
        self,
        budget: float,
        count: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Быстрые рекомендации по бонусам
        
        Args:
            budget: Доступный бюджет
            count: Количество рекомендаций
        
        Returns:
            Список рекомендаций
        """
        bonuses = self.db.get_best_bonuses()
        
        recommendations = []
        for bonus in bonuses:
            if bonus.optimal_deposit <= budget:
                recommendations.append({
                    "bookmaker": bonus.bookmaker,
                    "name": bonus.name,
                    "bonus_amount": bonus.max_bonus_amount,
                    "deposit_needed": bonus.optimal_deposit,
                    "expected_profit": bonus.expected_value,
                    "roi": bonus.roi,
                    "difficulty": bonus.difficulty,
                    "wagering": f"{bonus.wagering_multiplier}x"
                })
                
                if len(recommendations) >= count:
                    break
        
        return recommendations


class WageringEngine:
    """
    Движок отыгрыша бонусов
    Автоматический расчет и генерация ставок
    """
    
    def __init__(self, bonus: BookmakerBonus):
        self.bonus = bonus
    
    def calculate_optimal_stake(
        self,
        bankroll: float,
        remaining_turnover: float
    ) -> float:
        """
        Расчет оптимальной ставки
        
        Args:
            bankroll: Текущий банк
            remaining_turnover: Оставшийся оборот
        
        Returns:
            Оптимальная сумма ставки
        """
        # Базовая ставка: % от банка
        base_stake = bankroll * self.bonus.max_stake_percent
        
        # Ограничение по оставшемуся обороту
        if remaining_turnover > 0:
            # Не ставим больше чем нужно для отыгрыша
            max_stake = remaining_turnover / self._get_turnover_multiplier()
            base_stake = min(base_stake, max_stake)
        
        # Округление до сотен
        return round(base_stake / 100) * 100
    
    def _get_turnover_multiplier(self) -> float:
        """Множитель оборота для типа ставки"""
        if BetType.SINGLE in self.bonus.allowed_bet_types:
            return 1.0
        elif BetType.EXPRESS_2 in self.bonus.allowed_bet_types:
            return 2.0
        elif BetType.EXPRESS_3 in self.bonus.allowed_bet_types:
            return 3.0
        return 1.0
    
    def generate_bet(
        self,
        available_events: List[Dict[str, Any]],
        bankroll: float,
        remaining_turnover: float
    ) -> Optional[Dict[str, Any]]:
        """
        Генерация валидной ставки для отыгрыша
        
        Args:
            available_events: Доступные события
            bankroll: Текущий банк
            remaining_turnover: Оставшийся оборот
        
        Returns:
            Конфигурация ставки или None
        """
        # Определение типа ставки
        bet_type = self.bonus.allowed_bet_types[0] if self.bonus.allowed_bet_types else BetType.SINGLE
        
        # Расчет ставки
        stake = self.calculate_optimal_stake(bankroll, remaining_turnover)
        
        if stake <= 0:
            return None
        
        # Фильтрация событий по условиям
        valid_events = self._filter_valid_events(available_events, bet_type)
        
        if not valid_events:
            return None
        
        # Генерация ставки
        if bet_type == BetType.SINGLE:
            return self._generate_single_bet(valid_events, stake)
        else:
            return self._generate_express_bet(valid_events, stake, bet_type)
    
    def _filter_valid_events(
        self,
        events: List[Dict[str, Any]],
        bet_type: BetType
    ) -> List[Dict[str, Any]]:
        """Фильтрация событий по условиям отыгрыша"""
        valid = []
        
        for event in events:
            for odd in event.get("odds", []):
                # Проверка минимального кэфа
                if odd["value"] >= self.bonus.min_odds:
                    # Проверка рынка
                    if odd["market"] not in self.bonus.restricted_markets:
                        valid.append({
                            "event": event,
                            "odd": odd
                        })
        
        return valid
    
    def _generate_single_bet(
        self,
        valid_events: List[Dict[str, Any]],
        stake: float
    ) -> Dict[str, Any]:
        """Генерация ординара"""
        selected = random.choice(valid_events)
        
        return {
            "bet_type": "single",
            "event": selected["event"],
            "market": selected["odd"]["market"],
            "selection": selected["odd"]["selection"],
            "odds": selected["odd"]["value"],
            "stake": stake,
            "potential_win": stake * selected["odd"]["value"],
            "is_valid": True
        }
    
    def _generate_express_bet(
        self,
        valid_events: List[Dict[str, Any]],
        stake: float,
        bet_type: BetType
    ) -> Optional[Dict[str, Any]]:
        """Генерация экспресса"""
        # Определение количества событий
        if bet_type == BetType.EXPRESS_2:
            events_needed = 2
        elif bet_type == BetType.EXPRESS_3:
            events_needed = 3
        else:
            events_needed = random.randint(3, 5)
        
        if len(valid_events) < events_needed:
            return None
        
        # Выбор событий
        selected = random.sample(valid_events, events_needed)
        
        # Расчет общего кэфа
        total_odds = 1.0
        for s in selected:
            total_odds *= s["odd"]["value"]
        
        return {
            "bet_type": "express",
            "events": [s["event"] for s in selected],
            "selections": [s["odd"]["selection"] for s in selected],
            "markets": [s["odd"]["market"] for s in selected],
            "odds": [s["odd"]["value"] for s in selected],
            "total_odds": total_odds,
            "stake": stake,
            "potential_win": stake * total_odds,
            "is_valid": True
        }


class BonusSessionManager:
    """
    Менеджер сессий отыгрыша бонусов
    Управление активными сессиями и отслеживание прогресса
    """
    
    def __init__(self):
        self.sessions: Dict[str, BonusSession] = {}
        self.optimizer = BonusOptimizer()
    
    def create_session(
        self,
        user_id: str,
        bookmaker: str,
        deposit_amount: float
    ) -> Optional[BonusSession]:
        """
        Создание сессии отыгрыша
        
        Args:
            user_id: ID пользователя
            bookmaker: Название букмекера
            deposit_amount: Сумма депозита
        
        Returns:
            BonusSession или None
        """
        bonus = BonusDatabase.get_bonus(bookmaker)
        
        if not bonus:
            logger.error(f"Бонус для {bookmaker} не найден")
            return None
        
        # Расчет суммы бонуса
        bonus_amount = min(
            deposit_amount * bonus.bonus_percent,
            bonus.max_bonus_amount
        )
        
        # Расчет необходимого оборота
        if bonus.wagering_base == "bonus":
            required_turnover = bonus_amount * bonus.wagering_multiplier
        else:
            required_turnover = (bonus_amount + deposit_amount) * bonus.wagering_multiplier
        
        # Создание сессии
        session = BonusSession(
            id=f"{user_id}_{bookmaker}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            user_id=user_id,
            bonus=bonus,
            status=WageringStatus.ACTIVE,
            activated_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(days=bonus.deadline_days),
            deposit_amount=deposit_amount,
            bonus_amount=bonus_amount,
            current_balance=deposit_amount + bonus_amount,
            required_turnover=required_turnover
        )
        
        self.sessions[session.id] = session
        
        logger.info(
            f"🎁 Сессия создана: {bookmaker} | "
            f"Бонус: {bonus_amount}₽ | "
            f"Оборот: {required_turnover}₽"
        )
        
        return session
    
    def get_session(self, session_id: str) -> Optional[BonusSession]:
        """Получение сессии по ID"""
        return self.sessions.get(session_id)
    
    def get_user_sessions(self, user_id: str) -> List[BonusSession]:
        """Получение всех сессий пользователя"""
        return [s for s in self.sessions.values() if s.user_id == user_id]
    
    def update_session_balance(
        self,
        session_id: str,
        new_balance: float
    ):
        """Обновление баланса сессии"""
        session = self.sessions.get(session_id)
        
        if session:
            session.current_balance = new_balance
            
            logger.debug(f"💰 Баланс сессии {session_id} обновлен: {new_balance}₽")
    
    def record_bet(
        self,
        session_id: str,
        bet_data: Dict[str, Any],
        won: bool
    ):
        """
        Запись ставки в историю
        
        Args:
            session_id: ID сессии
            bet_data: Данные ставки
            won: Выиграла ли ставка
        """
        session = self.sessions.get(session_id)
        
        if not session:
            return
        
        # Обновление прогресса
        session.wagered_amount += bet_data.get("stake", 0)
        session.bets_placed += 1
        
        if won:
            session.bets_won += 1
            session.current_balance += bet_data.get("potential_win", 0) - bet_data.get("stake", 0)
        else:
            session.current_balance -= bet_data.get("stake", 0)
        
        # Запись в историю
        session.bets_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "bet_type": bet_data.get("bet_type"),
            "stake": bet_data.get("stake"),
            "odds": bet_data.get("total_odds") or bet_data.get("odds"),
            "won": won,
            "balance_after": session.current_balance
        })
        
        # Проверка завершения
        if session.wagering_progress >= 1.0:
            session.status = WageringStatus.COMPLETED
            logger.info(f"✅ Бонус {session.bonus.bookmaker} отыгран!")
        
        # Проверка банкротства
        if session.current_balance <= 0:
            session.status = WageringStatus.FORFEITED
            logger.warning(f"❌ Бонус {session.bonus.bookmaker} проигран")
    
    def get_session_report(self, session_id: str) -> Dict[str, Any]:
        """Отчет по сессии"""
        session = self.sessions.get(session_id)
        
        if not session:
            return {"error": "Сессия не найдена"}
        
        return {
            "session_id": session.id,
            "bookmaker": session.bonus.bookmaker,
            "bonus_name": session.bonus.name,
            "status": session.status.value,
            "progress": {
                "wagering_percent": session.wagering_progress * 100,
                "wagered": session.wagered_amount,
                "required": session.required_turnover,
                "remaining": session.remaining_turnover
            },
            "finances": {
                "deposit": session.deposit_amount,
                "bonus": session.bonus_amount,
                "current_balance": session.current_balance,
                "estimated_profit": session.estimated_profit
            },
            "statistics": {
                "bets_placed": session.bets_placed,
                "bets_won": session.bets_won,
                "win_rate": session.win_rate,
                "days_remaining": session.days_remaining,
                "is_expiring_soon": session.is_expiring_soon
            },
            "history": session.bets_history[-10:]  # Последние 10 ставок
        }


# Глобальные экземпляры
bonus_db = BonusDatabase()
bonus_optimizer = BonusOptimizer()
session_manager = BonusSessionManager()