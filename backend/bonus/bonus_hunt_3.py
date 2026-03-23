"""
Bonus Hunt 3.0 — Max Optimizer
Расчет оптимального плана для максимального отыгрыша бонусов
С учетом текущего бюджета и балансов
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger


@dataclass
class BookmakerMaxBonus:
    """Максимальный бонус БК с точными расчетами"""
    bookmaker: str
    bonus_name: str
    bonus_type: str
    
    # Параметры бонуса
    bonus_percent: float  # 100% = 1.0, 200% = 2.0
    max_bonus_amount: float  # Максимальная сумма бонуса
    min_deposit: float  # Минимальный депозит
    optimal_deposit: float  # Оптимальный депозит (для макс. бонуса)
    
    # Отыгрыш
    wagering: float  # 5x
    min_odds: float  # 1.5
    deadline_days: int  # 30 дней
    
    # EV расчет
    ev_percent: float  # 75% = 0.75
    expected_value: float  # Ожидаемая ценность
    
    # Статус
    registered: bool = False
    current_balance: float = 0.0  # Уже есть на счету
    needs_deposit: float = 0.0  # Сколько нужно донести
    
    @property
    def is_fully_funded(self) -> bool:
        """Полностью ли профинансирован"""
        return self.current_balance >= self.optimal_deposit
    
    @property
    def funding_progress(self) -> float:
        """Прогресс финансирования"""
        if self.optimal_deposit == 0:
            return 1.0
        return min(1.0, self.current_balance / self.optimal_deposit)


@dataclass
class OptimizedPlan:
    """Оптимальный план отыгрыша"""
    user_id: str
    total_budget: float  # Сколько денег есть всего
    total_needed: float  # Сколько нужно для макс. бонусов
    
    # Список БК отсортированный по приоритету
    bookmakers: List[BookmakerMaxBonus] = field(default_factory=list)
    
    # Финансы
    total_bonus: float = 0.0  # Общая сумма бонусов
    total_ev: float = 0.0  # Общая ожидаемая ценность
    budget_deficit: float = 0.0  # Сколько не хватает
    
    # Пошаговый план
    steps: List[Dict[str, Any]] = field(default_factory=list)
    
    @property
    def is_fully_funded(self) -> bool:
        return self.budget_deficit <= 0
    
    @property
    def roi(self) -> float:
        """ROI плана"""
        if self.total_needed == 0:
            return 0.0
        return (self.total_ev / self.total_needed) * 100


class BonusMaxOptimizer:
    """
    Оптимизатор бонусов
    Рассчитывает оптимальный план для максимального отыгрыша
    """
    
    # Полная база всех БК с МАКСИМАЛЬНЫМИ бонусами
    ALL_BONUSES = {
        "olimp": {
            "welcome": {
                "name": "Приветственный фрибет 100%",
                "bonus_percent": 1.0,
                "max_bonus": 20000,  # Максимум 20к
                "min_deposit": 500,
                "wagering": 1.0,  # 1x - просто поставить
                "min_odds": 1.5,
                "deadline_days": 10,
                "ev_percent": 0.85
            }
        },
        "marathon": {
            "welcome": {
                "name": "Приветственный бонус 100%",
                "bonus_percent": 1.0,
                "max_bonus": 10000,
                "min_deposit": 1000,
                "wagering": 5.0,
                "min_odds": 1.5,
                "deadline_days": 30,
                "ev_percent": 0.75
            }
        },
        "fonbet": {
            "welcome": {
                "name": "Приветственный пакет 100%",
                "bonus_percent": 1.0,
                "max_bonus": 15000,
                "min_deposit": 500,
                "wagering": 6.0,
                "min_odds": 1.6,
                "deadline_days": 30,
                "ev_percent": 0.70
            }
        },
        "1xbet": {
            "welcome": {
                "name": "Приветственный бонус 200%",
                "bonus_percent": 2.0,
                "max_bonus": 20000,
                "min_deposit": 100,
                "wagering": 5.0,
                "min_odds": 1.4,
                "deadline_days": 30,
                "ev_percent": 0.60
            }
        },
        "betwinner": {
            "welcome": {
                "name": "Приветственный пакет 100%",
                "bonus_percent": 1.0,
                "max_bonus": 15000,
                "min_deposit": 100,
                "wagering": 5.0,
                "min_odds": 1.4,
                "deadline_days": 30,
                "ev_percent": 0.65
            }
        },
        "pinnacle": {
            "deposit": {
                "name": "Депозитный бонус 10%",
                "bonus_percent": 0.10,
                "max_bonus": 5000,
                "min_deposit": 5000,
                "wagering": 3.0,
                "min_odds": 1.4,
                "deadline_days": 14,
                "ev_percent": 0.80
            }
        },
        "vkbet": {
            "welcome": {
                "name": "Приветственный фрибет",
                "bonus_percent": 1.0,
                "max_bonus": 5000,
                "min_deposit": 500,
                "wagering": 1.0,
                "min_odds": 1.5,
                "deadline_days": 7,
                "ev_percent": 0.90
            }
        },
        "betboom": {
            "welcome": {
                "name": "Приветственный бонус 100%",
                "bonus_percent": 1.0,
                "max_bonus": 15000,
                "min_deposit": 1000,
                "wagering": 4.0,
                "min_odds": 1.5,
                "deadline_days": 30,
                "ev_percent": 0.75
            }
        }
    }
    
    def calculate_optimal_deposit(
        self,
        bonus_data: Dict[str, Any]
    ) -> float:
        """
        Расчет оптимального депозита для получения МАКСИМАЛЬНОГО бонуса
        
        Формула:
        Если bonus_percent * deposit <= max_bonus → deposit = max_bonus / bonus_percent
        Иначе → deposit = max_bonus / bonus_percent (ограничиваем максимумом)
        """
        bonus_percent = bonus_data.get("bonus_percent", 1.0)
        max_bonus = bonus_data.get("max_bonus", 0)
        
        # Оптимальный депозит для получения макс. бонуса
        optimal = max_bonus / bonus_percent if bonus_percent > 0 else 0
        
        # Проверка минимального депозита
        min_deposit = bonus_data.get("min_deposit", 0)
        
        return max(optimal, min_deposit)
    
    def create_optimized_plan(
        self,
        user_id: str,
        total_budget: float,
        existing_balances: Dict[str, float] = None
    ) -> OptimizedPlan:
        """
        Создание оптимального плана отыгрыша
        
        Args:
            user_id: ID пользователя
            total_budget: Сколько денег есть всего
            existing_balances: Текущие балансы по БК {"marathon": 5000, ...}
        
        Returns:
            OptimizedPlan с полным расчетом
        """
        plan = OptimizedPlan(
            user_id=user_id,
            total_budget=total_budget,
            total_needed=0
        )
        
        existing_balances = existing_balances or {}
        
        # Сбор всех БК с расчетами
        for bk_name, bonuses in self.ALL_BONUSES.items():
            for bonus_type, bonus_data in bonuses.items():
                # Расчет оптимального депозита
                optimal_deposit = self.calculate_optimal_deposit(bonus_data)
                
                # Расчет бонуса
                bonus_amount = min(
                    optimal_deposit * bonus_data["bonus_percent"],
                    bonus_data["max_bonus"]
                )
                
                # EV
                ev = bonus_amount * bonus_data.get("ev_percent", 0.75)
                
                # Текущий баланс
                current_balance = existing_balances.get(bk_name, 0)
                
                # Сколько нужно донести
                needs_deposit = max(0, optimal_deposit - current_balance)
                
                bk_bonus = BookmakerMaxBonus(
                    bookmaker=bk_name,
                    bonus_name=bonus_data["name"],
                    bonus_type=bonus_type,
                    bonus_percent=bonus_data["bonus_percent"],
                    max_bonus_amount=bonus_data["max_bonus"],
                    min_deposit=bonus_data.get("min_deposit", 0),
                    optimal_deposit=optimal_deposit,
                    wagering=bonus_data.get("wagering", 1.0),
                    min_odds=bonus_data.get("min_odds", 1.5),
                    deadline_days=bonus_data.get("deadline_days", 30),
                    ev_percent=bonus_data.get("ev_percent", 0.75),
                    expected_value=ev,
                    current_balance=current_balance,
                    needs_deposit=needs_deposit
                )
                
                plan.bookmakers.append(bk_bonus)
                plan.total_needed += needs_deposit
                plan.total_bonus += bonus_amount
                plan.total_ev += ev
        
        # Сортировка: сначала где больше EV и меньше депозит
        plan.bookmakers.sort(
            key=lambda x: (x.expected_value / max(x.needs_deposit, 1)),
            reverse=True
        )
        
        # Проверка бюджета
        plan.budget_deficit = plan.total_needed - total_budget
        
        # Генерация пошагового плана
        plan.steps = self._generate_steps(plan)
        
        logger.info(
            f"🎁 Создан оптимальный план: "
            f"нужно {plan.total_needed}₽, "
            f"бонусы {plan.total_bonus}₽, "
            f"EV {plan.total_ev}₽, "
            f"дефицит {plan.budget_deficit}₽"
        )
        
        return plan
    
    def _generate_steps(
        self,
        plan: OptimizedPlan
    ) -> List[Dict[str, Any]]:
        """Генерация пошагового плана"""
        steps = []
        remaining_budget = plan.total_budget
        
        step_num = 1
        for bk in plan.bookmakers:
            if bk.needs_deposit <= 0:
                # Уже есть деньги на счету
                steps.append({
                    "step": step_num,
                    "action": "activate",
                    "bookmaker": bk.bookmaker,
                    "message": f"✅ {bk.bookmaker}: на счету {bk.current_balance}₽. Активируй бонус!",
                    "amount": 0,
                    "priority": "low"
                })
            elif bk.needs_deposit <= remaining_budget:
                # Можем профинансировать
                steps.append({
                    "step": step_num,
                    "action": "deposit",
                    "bookmaker": bk.bookmaker,
                    "bonus": bk.bonus_name,
                    "current_balance": bk.current_balance,
                    "needs_deposit": bk.needs_deposit,
                    "optimal_deposit": bk.optimal_deposit,
                    "bonus_amount": bk.max_bonus_amount,
                    "message": f"💳 {bk.bookmaker}: пополни на {bk.needs_deposit}₽ → получи {bk.max_bonus_amount}₽ бонус",
                    "amount": bk.needs_deposit,
                    "priority": "high" if bk.ev_percent > 0.8 else "medium",
                    "ev": bk.expected_value
                })
                remaining_budget -= bk.needs_deposit
            else:
                # Недостаточно бюджета
                steps.append({
                    "step": step_num,
                    "action": "skip",
                    "bookmaker": bk.bookmaker,
                    "bonus": bk.bonus_name,
                    "needs_deposit": bk.needs_deposit,
                    "message": f"⏭️ {bk.bookmaker}: нужно {bk.needs_deposit}₽ (недостаточно бюджета)",
                    "amount": bk.needs_deposit,
                    "priority": "skip"
                })
            
            step_num += 1
        
        # Добавление финального шага
        if plan.budget_deficit <= 0:
            steps.append({
                "step": step_num,
                "action": "summary",
                "message": f"🎉 Все БК профинансированы! Ожидаемый профит: {plan.total_ev:.0f}₽",
                "total_bonus": plan.total_bonus,
                "total_ev": plan.total_ev
            })
        else:
            steps.append({
                "step": step_num,
                "action": "warning",
                "message": f"⚠️ Нужно еще {plan.budget_deficit}₽ для всех бонусов",
                "deficit": plan.budget_deficit
            })
        
        return steps
    
    def get_affordable_bonuses(
        self,
        total_budget: float,
        existing_balances: Dict[str, float] = None
    ) -> List[Dict[str, Any]]:
        """
        Список бонусов которые можно получить с текущим бюджетом
        
        Returns:
            Отсортированный список доступных бонусов
        """
        affordable = []
        remaining = total_budget
        existing_balances = existing_balances or {}
        
        for bk_name, bonuses in self.ALL_BONUSES.items():
            for bonus_type, bonus_data in bonuses.items():
                optimal_deposit = self.calculate_optimal_deposit(bonus_data)
                current_balance = existing_balances.get(bk_name, 0)
                needs_deposit = max(0, optimal_deposit - current_balance)
                
                if needs_deposit <= remaining:
                    bonus_amount = min(
                        optimal_deposit * bonus_data["bonus_percent"],
                        bonus_data["max_bonus"]
                    )
                    ev = bonus_amount * bonus_data.get("ev_percent", 0.75)
                    
                    affordable.append({
                        "bookmaker": bk_name,
                        "bonus_name": bonus_data["name"],
                        "bonus_amount": bonus_amount,
                        "needs_deposit": needs_deposit,
                        "current_balance": current_balance,
                        "ev": ev,
                        "wagering": bonus_data.get("wagering", 1.0),
                        "priority": "high" if ev / max(needs_deposit, 1) > 0.7 else "medium"
                    })
                    remaining -= needs_deposit
        
        # Сортировка по ROI
        affordable.sort(key=lambda x: x["ev"] / max(x["needs_deposit"], 1), reverse=True)
        
        return affordable


class BonusHuntSession3:
    """
    Сессия охоты за бонусами v3.0
    С полным учетом балансов и пошаговым ведением
    """
    
    def __init__(
        self,
        user_id: str,
        total_budget: float,
        existing_balances: Dict[str, float] = None
    ):
        self.user_id = user_id
        self.total_budget = total_budget
        self.existing_balances = existing_balances or {}
        
        self.optimizer = BonusMaxOptimizer()
        self.plan: Optional[OptimizedPlan] = None
        
        self.current_step: int = 0
        self.completed_steps: List[int] = []
        
        # История действий
        self.actions_log: List[Dict[str, Any]] = []
    
    def calculate_plan(self) -> OptimizedPlan:
        """Расчет оптимального плана"""
        self.plan = self.optimizer.create_optimized_plan(
            user_id=self.user_id,
            total_budget=self.total_budget,
            existing_balances=self.existing_balances
        )
        return self.plan
    
    def get_current_step(self) -> Optional[Dict[str, Any]]:
        """Получение текущего шага"""
        if not self.plan:
            return None
        
        if self.current_step >= len(self.plan.steps):
            return None
        
        return self.plan.steps[self.current_step]
    
    def mark_step_completed(self, step_index: int = None):
        """Отметка шага выполненным"""
        if step_index is None:
            step_index = self.current_step
        
        if step_index not in self.completed_steps:
            self.completed_steps.append(step_index)
            self.current_step = step_index + 1
        
        self.actions_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "action": "step_completed",
            "step": step_index
        })
    
    def update_balance(self, bookmaker: str, new_balance: float):
        """Обновление баланса БК"""
        self.existing_balances[bookmaker] = new_balance
        
        self.actions_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "action": "balance_update",
            "bookmaker": bookmaker,
            "balance": new_balance
        })
        
        # Пересчет плана если нужно
        if self.plan:
            for bk in self.plan.bookmakers:
                if bk.bookmaker == bookmaker:
                    bk.current_balance = new_balance
                    bk.needs_deposit = max(0, bk.optimal_deposit - new_balance)
                    break
    
    def get_full_status(self) -> Dict[str, Any]:
        """Полный статус сессии"""
        if not self.plan:
            return {"error": "План не рассчитан"}
        
        return {
            "user_id": self.user_id,
            "budget": self.total_budget,
            "plan": {
                "total_needed": self.plan.total_needed,
                "total_bonus": self.plan.total_bonus,
                "total_ev": self.plan.total_ev,
                "deficit": self.plan.budget_deficit,
                "roi": self.plan.roi
            },
            "progress": {
                "current_step": self.current_step,
                "total_steps": len(self.plan.steps),
                "completed": len(self.completed_steps)
            },
            "current_action": self.get_current_step(),
            "bookmakers": [
                {
                    "name": bk.bookmaker,
                    "bonus": bk.bonus_name,
                    "max_amount": bk.max_bonus_amount,
                    "optimal_deposit": bk.optimal_deposit,
                    "current_balance": bk.current_balance,
                    "needs_deposit": bk.needs_deposit,
                    "funded": bk.is_fully_funded,
                    "progress": bk.funding_progress
                }
                for bk in self.plan.bookmakers
            ]
        }
    
    def get_text_report(self) -> str:
        """Текстовый отчет"""
        if not self.plan:
            return "План не рассчитан"
        
        report = f"""
🎁 **ОПТИМАЛЬНЫЙ ПЛАН ОТЫГРЫША**

💰 **Бюджет:** {self.total_budget}₽
📊 **Нужно:** {self.plan.total_needed}₽
🎯 **Бонусы:** {self.plan.total_bonus}₽
💵 **Ожидаемый профит:** {self.plan.total_ev}₽
📈 **ROI:** {self.plan.roi:.1f}%
"""
        
        if self.plan.budget_deficit > 0:
            report += f"\n⚠️ **Не хватает:** {self.plan.budget_deficit}₽\n"
        
        report += f"\n📋 **Пошаговый план:**\n"
        
        for step in self.plan.steps[:10]:  # Первые 10 шагов
            emoji = "✅" if step["step"] in self.completed_steps else "⏳"
            report += f"\n{emoji} **Шаг {step['step']}:** {step['message']}"
        
        return report


# Глобальный менеджер сессий
class BonusHunt3Manager:
    """Менеджер сессий охоты за бонусами v3.0"""
    
    def __init__(self):
        self.sessions: Dict[str, BonusHuntSession3] = {}
        self.optimizer = BonusMaxOptimizer()
    
    def create_session(
        self,
        user_id: str,
        total_budget: float,
        existing_balances: Dict[str, float] = None
    ) -> BonusHuntSession3:
        """Создание новой сессии"""
        session = BonusHuntSession3(
            user_id=user_id,
            total_budget=total_budget,
            existing_balances=existing_balances
        )
        
        session.calculate_plan()
        
        self.sessions[user_id] = session
        
        logger.info(
            f"🎁 Сессия создана: {user_id}, "
            f"бюджет {total_budget}₽, "
            f"EV {session.plan.total_ev}₽"
        )
        
        return session
    
    def get_session(self, user_id: str) -> Optional[BonusHuntSession3]:
        """Получение сессии"""
        return self.sessions.get(user_id)
    
    def get_affordable_bonuses(
        self,
        budget: float,
        balances: Dict[str, float] = None
    ) -> List[Dict[str, Any]]:
        """Быстрый просмотр доступных бонусов"""
        return self.optimizer.get_affordable_bonuses(budget, balances)


# Глобальный менеджер
bonus_hunt_3_manager = BonusHunt3Manager()
