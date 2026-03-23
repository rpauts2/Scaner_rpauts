"""
Bonus Hunting 2.0 Module
Полная автоматизация отыгрыша бонусов с мониторингом балансов
"""
import asyncio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from loguru import logger
from enum import Enum


class BonusHuntStatus(Enum):
    """Статус охоты за бонусами"""
    PLANNING = "planning"  # Планирование
    REGISTRATION = "registration"  # Регистрация в БК
    DEPOSIT = "deposit"  # Депозит
    ACTIVATION = "activation"  # Активация бонуса
    WAGERING = "wagering"  # Отгрыш
    WITHDRAWAL = "withdrawal"  # Вывод
    COMPLETED = "completed"  # Завершено
    ON_HOLD = "on_hold"  # На паузе (нужно пополнить)


@dataclass
class BookmakerRequirement:
    """Требования по БК"""
    bookmaker: str
    bonus_name: str
    bonus_type: str
    bonus_amount: float
    min_deposit: float
    recommended_deposit: float  # Оптимальная сумма для отыгрыша
    wagering_requirement: float  # x5 = 5x
    min_odds: float
    deadline_days: int
    ev_expected: float  # Ожидаемая ценность
    
    # Статус
    registered: bool = False
    deposited: bool = False
    bonus_activated: bool = False
    wagering_progress: float = 0.0
    completed: bool = False


@dataclass
class BonusHuntSession:
    """Сессия охоты за бонусами"""
    id: str
    user_id: str
    created_at: datetime = field(default_factory=datetime.utcnow)
    
    # Список БК для отыгрыша
    bookmakers: List[BookmakerRequirement] = field(default_factory=list)
    
    # Балансы по БК
    balances: Dict[str, float] = field(default_factory=dict)
    
    # Статус
    status: BonusHuntStatus = BonusHuntStatus.PLANNING
    
    # Финансы
    total_deposited: float = 0.0
    total_wagered: float = 0.0
    total_withdrawn: float = 0.0
    expected_profit: float = 0.0
    
    # История действий
    actions_log: List[Dict[str, Any]] = field(default_factory=list)
    
    @property
    def total_bonus_amount(self) -> float:
        return sum(bk.bonus_amount for bk in self.bookmakers)
    
    @property
    def completion_progress(self) -> float:
        if not self.bookmakers:
            return 0.0
        completed = sum(1 for bk in self.bookmakers if bk.completed)
        return completed / len(self.bookmakers)
    
    @property
    def needs_rebalancing(self) -> bool:
        """Требуется ли ребалансировка балансов"""
        # Проверка: есть ли БК с балансом < min_bet при активном отыгрыше
        for bk in self.bookmakers:
            if bk.status == BonusHuntStatus.WAGERING:
                current_balance = self.balances.get(bk.bookmaker, 0)
                if current_balance < 1000:  # Мин. ставка для отыгрыша
                    return True
        return False


class BonusHuntPlanner:
    """
    Планировщик охоты за бонусами
    """
    
    # Полная база бонусов всех БК
    ALL_BONUSES = {
        "marathon": {
            "welcome": {
                "name": "Приветственный бонус",
                "amount": 10000,
                "min_deposit": 1000,
                "recommended_deposit": 10000,
                "wagering": 5.0,
                "min_odds": 1.5,
                "deadline_days": 30,
                "ev_percent": 0.75
            },
            "app_freebet": {
                "name": "Фрибет за приложение",
                "amount": 500,
                "min_deposit": 0,
                "recommended_deposit": 0,
                "wagering": 1.0,
                "min_odds": 1.3,
                "deadline_days": 7,
                "ev_percent": 0.9
            }
        },
        "fonbet": {
            "welcome": {
                "name": "Приветственный пакет",
                "amount": 15000,
                "min_deposit": 500,
                "recommended_deposit": 15000,
                "wagering": 6.0,
                "min_odds": 1.6,
                "deadline_days": 30,
                "ev_percent": 0.7
            },
            "app_freebet": {
                "name": "Фрибет в приложении",
                "amount": 300,
                "min_deposit": 0,
                "recommended_deposit": 0,
                "wagering": 1.0,
                "min_odds": 1.2,
                "deadline_days": 5,
                "ev_percent": 0.95
            }
        },
        "olimp": {
            "welcome": {
                "name": "Приветственный фрибет",
                "amount": 1000,
                "min_deposit": 500,
                "recommended_deposit": 1000,
                "wagering": 1.0,
                "min_odds": 1.5,
                "deadline_days": 10,
                "ev_percent": 0.85
            }
        },
        "pinnacle": {
            "deposit": {
                "name": "Депозитный бонус 10%",
                "amount_percent": 0.10,
                "max_amount": 5000,
                "min_deposit": 5000,
                "recommended_deposit": 50000,
                "wagering": 3.0,
                "min_odds": 1.4,
                "deadline_days": 14,
                "ev_percent": 0.8
            }
        },
        "betwinner": {
            "welcome": {
                "name": "Приветственный пакет 100%",
                "amount_percent": 1.0,
                "max_amount": 15000,
                "min_deposit": 100,
                "recommended_deposit": 15000,
                "wagering": 5.0,
                "min_odds": 1.4,
                "deadline_days": 30,
                "ev_percent": 0.65
            }
        },
        "1xbet": {
            "welcome": {
                "name": "Приветственный бонус 200%",
                "amount_percent": 2.0,
                "max_amount": 20000,
                "min_deposit": 100,
                "recommended_deposit": 10000,
                "wagering": 5.0,
                "min_odds": 1.4,
                "deadline_days": 30,
                "ev_percent": 0.6
            }
        }
    }
    
    def create_hunt_plan(
        self,
        user_id: str,
        available_bookmakers: List[str] = None,
        total_budget: float = None
    ) -> BonusHuntSession:
        """
        Создание плана охоты за бонусами
        
        Args:
            user_id: ID пользователя
            available_bookmakers: Список доступных БК (если None — все)
            total_budget: Общий бюджет (если None — без ограничений)
        
        Returns:
            BonusHuntSession с планом
        """
        session = BonusHuntSession(
            id=f"hunt_{user_id}_{datetime.utcnow().strftime('%Y%m%d')}",
            user_id=user_id
        )
        
        # Сбор всех доступных бонусов
        for bk_name in (available_bookmakers or self.ALL_BONUSES.keys()):
            if bk_name not in self.ALL_BONUSES:
                continue
            
            for bonus_type, bonus_data in self.ALL_BONUSES[bk_name].items():
                # Расчет суммы бонуса
                if "amount" in bonus_data:
                    bonus_amount = bonus_data["amount"]
                elif "amount_percent" in bonus_data:
                    deposit = bonus_data.get("recommended_deposit", 0)
                    bonus_amount = min(
                        deposit * bonus_data["amount_percent"],
                        bonus_data.get("max_amount", float('inf'))
                    )
                else:
                    bonus_amount = 0
                
                # Ожидаемая ценность
                ev_expected = bonus_amount * bonus_data.get("ev_percent", 0.75)
                
                requirement = BookmakerRequirement(
                    bookmaker=bk_name,
                    bonus_name=bonus_data["name"],
                    bonus_type=bonus_type,
                    bonus_amount=bonus_amount,
                    min_deposit=bonus_data.get("min_deposit", 0),
                    recommended_deposit=bonus_data.get("recommended_deposit", 0),
                    wagering_requirement=bonus_data.get("wagering", 1.0),
                    min_odds=bonus_data.get("min_odds", 1.5),
                    deadline_days=bonus_data.get("deadline_days", 30),
                    ev_expected=ev_expected
                )
                
                session.bookmakers.append(requirement)
                session.expected_profit += ev_expected
        
        # Сортировка по EV (лучшие сначала)
        session.bookmakers.sort(key=lambda x: x.ev_expected, reverse=True)
        
        # Проверка бюджета
        if total_budget:
            total_needed = sum(bk.recommended_deposit for bk in session.bookmakers)
            
            if total_needed > total_budget:
                logger.warning(
                    f"⚠️ Бюджет {total_budget}₽ недостаточен. "
                    f"Нужно {total_needed}₽"
                )
                
                # Урезаем план по бюджету
                remaining = total_budget
                for bk in session.bookmakers[:]:
                    if bk.recommended_deposit > remaining:
                        session.bookmakers.remove(bk)
                    else:
                        remaining -= bk.recommended_deposit
        
        session.total_deposited = sum(bk.recommended_deposit for bk in session.bookmakers)
        
        logger.info(
            f"🎁 Создан план охоты: {len(session.bookmakers)} БК, "
            f"депозит {session.total_deposited}₽, профит {session.expected_profit}₽"
        )
        
        return session
    
    def get_registration_queue(self, session: BonusHuntSession) -> List[Dict[str, Any]]:
        """Очередь регистрации по БК"""
        queue = []
        
        for bk in session.bookmakers:
            if not bk.registered:
                queue.append({
                    "bookmaker": bk.bookmaker,
                    "bonus_name": bk.bonus_name,
                    "bonus_amount": bk.bonus_amount,
                    "min_deposit": bk.min_deposit,
                    "recommended_deposit": bk.recommended_deposit,
                    "priority": "high" if bk.ev_expected > 5000 else "medium"
                })
        
        return queue
    
    def get_deposit_instructions(self, session: BonusHuntSession) -> Dict[str, Any]:
        """Инструкции по депозитам"""
        instructions = []
        total_needed = 0
        
        for bk in session.bookmakers:
            if bk.registered and not bk.deposited:
                instructions.append({
                    "bookmaker": bk.bookmaker,
                    "amount": bk.recommended_deposit,
                    "purpose": f"Отгрыш {bk.bonus_name} ({bk.bonus_amount}₽)",
                    "deadline": f"{bk.deadline_days} дней"
                })
                total_needed += bk.recommended_deposit
        
        return {
            "total_needed": total_needed,
            "instructions": instructions
        }


class BonusHuntBalancer:
    """
    Балансировщик балансов между БК
    """
    
    def __init__(self, session: BonusHuntSession):
        self.session = session
    
    def check_balances(self) -> Dict[str, Any]:
        """Проверка балансов по БК"""
        alerts = []
        recommendations = []
        
        for bk in self.session.bookmakers:
            if not bk.deposited:
                continue
            
            current_balance = self.session.balances.get(bk.bookmaker, 0)
            
            # Проверка на низкий баланс
            if bk.status == BonusHuntStatus.WAGERING:
                if current_balance < 1000:
                    alerts.append({
                        "type": "low_balance",
                        "bookmaker": bk.bookmaker,
                        "current_balance": current_balance,
                        "needed": 5000,
                        "message": f"⚠️ {bk.bookmaker}: баланс {current_balance}₽. Нужно 5000₽ для отыгрыша"
                    })
                    
                    # Поиск откуда взять деньги
                    for other_bk in self.session.bookmakers:
                        other_balance = self.session.balances.get(other_bk.bookmaker, 0)
                        
                        if other_bk.bookmaker != bk.bookmaker and other_balance >= 5000:
                            recommendations.append({
                                "action": "transfer",
                                "from": other_bk.bookmaker,
                                "to": bk.bookmaker,
                                "amount": 5000,
                                "reason": "Ребалансировка для отыгрыша"
                            })
                            break
                    else:
                        recommendations.append({
                            "action": "deposit",
                            "bookmaker": bk.bookmaker,
                            "amount": 5000,
                            "reason": "Низкий баланс для отыгрыша"
                        })
            
            # Проверка на высокий баланс (пора выводить)
            if bk.status == BonusHuntStatus.COMPLETED:
                if current_balance > 10000:
                    recommendations.append({
                        "action": "withdraw",
                        "bookmaker": bk.bookmaker,
                        "amount": current_balance - 5000,
                        "reason": "Бонус отыгран, пора вывести"
                    })
        
        return {
            "balances": dict(self.session.balances),
            "alerts": alerts,
            "recommendations": recommendations,
            "needs_action": len(alerts) > 0 or len(recommendations) > 0
        }
    
    def get_rebalance_plan(self) -> Optional[Dict[str, Any]]:
        """План ребалансировки"""
        balance_check = self.check_balances()
        
        if not balance_check["needs_action"]:
            return None
        
        # Группировка рекомендаций
        deposits = [r for r in balance_check["recommendations"] if r["action"] == "deposit"]
        withdrawals = [r for r in balance_check["recommendations"] if r["action"] == "withdraw"]
        transfers = [r for r in balance_check["recommendations"] if r["action"] == "transfer"]
        
        return {
            "deposits": deposits,
            "withdrawals": withdrawals,
            "transfers": transfers,
            "total_deposit_needed": sum(d["amount"] for d in deposits),
            "total_can_withdraw": sum(w["amount"] for w in withdrawals),
            "alerts": balance_check["alerts"]
        }


class BonusHuntAutoController:
    """
    Автоматический контроллер охоты за бонусами
    Полное ведение пользователя от регистрации до вывода
    """
    
    def __init__(self):
        self.planner = BonusHuntPlanner()
        self.active_sessions: Dict[str, BonusHuntSession] = {}
    
    def create_new_hunt(
        self,
        user_id: str,
        budget: float = None
    ) -> BonusHuntSession:
        """Создание новой охоты за бонусами"""
        session = self.planner.create_hunt_plan(user_id, total_budget=budget)
        self.active_sessions[session.id] = session
        
        logger.info(f"🎁 Новая охота создана: {session.id}")
        
        return session
    
    def get_hunt_status(self, session_id: str) -> Dict[str, Any]:
        """Полный статус охоты"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return {"error": "Сессия не найдена"}
        
        # Проверка балансов
        balancer = BonusHuntBalancer(session)
        balance_status = balancer.check_balances()
        
        # План ребалансировки
        rebalance_plan = balancer.get_rebalance_plan()
        
        return {
            "session_id": session.id,
            "user_id": session.user_id,
            "status": session.status.value,
            "progress": {
                "completed": sum(1 for bk in session.bookmakers if bk.completed),
                "total": len(session.bookmakers),
                "percent": session.completion_progress * 100
            },
            "finances": {
                "deposited": session.total_deposited,
                "wagered": session.total_wagered,
                "withdrawn": session.total_withdrawn,
                "expected_profit": session.expected_profit,
                "current_balances": session.balances
            },
            "bookmakers": [
                {
                    "name": bk.bookmaker,
                    "bonus": bk.bonus_name,
                    "amount": bk.bonus_amount,
                    "status": bk.status.value if hasattr(bk, 'status') else "pending",
                    "progress": bk.wagering_progress,
                    "registered": bk.registered,
                    "deposited": bk.deposited
                }
                for bk in session.bookmakers
            ],
            "balance_alerts": balance_status["alerts"],
            "rebalance_plan": rebalance_plan
        }
    
    def update_balance(self, session_id: str, bookmaker: str, balance: float):
        """Обновление баланса БК"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return
        
        session.balances[bookmaker] = balance
        
        # Логирование
        session.actions_log.append({
            "timestamp": datetime.utcnow().isoformat(),
            "action": "balance_update",
            "bookmaker": bookmaker,
            "balance": balance
        })
        
        logger.debug(f"💰 Баланс {bookmaker} обновлен: {balance}₽")
    
    def mark_registered(self, session_id: str, bookmaker: str):
        """Отметка о регистрации в БК"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return
        
        for bk in session.bookmakers:
            if bk.bookmaker == bookmaker:
                bk.registered = True
                
                session.actions_log.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "action": "registered",
                    "bookmaker": bookmaker
                })
                
                logger.info(f"✅ Регистрация в {bookmaker} отмечена")
                break
    
    def mark_deposited(self, session_id: str, bookmaker: str, amount: float):
        """Отметка о депозите"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return
        
        for bk in session.bookmakers:
            if bk.bookmaker == bookmaker:
                bk.deposited = True
                session.total_deposited += amount
                
                session.actions_log.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "action": "deposited",
                    "bookmaker": bookmaker,
                    "amount": amount
                })
                
                logger.info(f"💰 Депозит в {bookmaker}: {amount}₽")
                break
    
    def get_next_action(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Получение следующего действия для пользователя"""
        session = self.active_sessions.get(session_id)
        
        if not session:
            return None
        
        # Проверка ребалансировки
        balancer = BonusHuntBalancer(session)
        rebalance = balancer.get_rebalance_plan()
        
        if rebalance and rebalance["deposits"]:
            deposit = rebalance["deposits"][0]
            return {
                "type": "deposit_required",
                "priority": "high",
                "bookmaker": deposit["bookmaker"],
                "amount": deposit["amount"],
                "reason": deposit["reason"],
                "message": f"Пополните {deposit['bookmaker']} на {deposit['amount']}₽"
            }
        
        # Поиск следующей БК для регистрации
        for bk in session.bookmakers:
            if not bk.registered:
                return {
                    "type": "register",
                    "priority": "medium",
                    "bookmaker": bk.bookmaker,
                    "bonus": bk.bonus_name,
                    "amount": bk.bonus_amount,
                    "deposit_needed": bk.recommended_deposit,
                    "message": f"Зарегистрируйтесь в {bk.bookmaker} и внесите {bk.recommended_deposit}₽"
                }
        
        # Поиск следующей БК для депозита
        for bk in session.bookmakers:
            if bk.registered and not bk.deposited:
                return {
                    "type": "deposit",
                    "priority": "medium",
                    "bookmaker": bk.bookmaker,
                    "amount": bk.recommended_deposit,
                    "message": f"Внесите {bk.recommended_deposit}₽ в {bk.bookmaker}"
                }
        
        # Все БК активны — проверяем отыгрыш
        for bk in session.bookmakers:
            if bk.deposited and not bk.completed and bk.wagering_progress < 1.0:
                return {
                    "type": "wager",
                    "priority": "low",
                    "bookmaker": bk.bookmaker,
                    "progress": bk.wagering_progress,
                    "message": f"Отыгрыш в {bk.bookmaker}: {bk.wagering_progress:.1%}"
                }
        
        return {
            "type": "completed",
            "message": "Все бонусы отыграны! 🎉"
        }
    
    def get_full_report(self, session_id: str) -> str:
        """Полный отчет в текстовом виде"""
        status = self.get_hunt_status(session_id)
        
        if "error" in status:
            return status["error"]
        
        report = f"""
🎁 **ОТЧЕТ ПО БОНУСАМ**

📊 **Прогресс:** {status['progress']['completed']}/{status['progress']['total']} ({status['progress']['percent']:.1f}%)

💰 **Финансы:**
• Депонировано: {status['finances']['deposited']:.0f}₽
• Отгрызано: {status['finances']['wagered']:.0f}₽
• Выведено: {status['finances']['withdrawn']:.0f}₽
• Ожидаемый профит: {status['finances']['expected_profit']:.0f}₽

📋 **Букмекеры:**
"""
        
        for bk in status['bookmakers']:
            emoji = "✅" if bk.get('completed') else "⏳" if bk.get('deposited') else "⭕"
            report += f"{emoji} {bk['name']}: {bk['bonus']} ({bk['amount']}₽)\n"
        
        if status['balance_alerts']:
            report += "\n⚠️ **Требуют внимания:**\n"
            for alert in status['balance_alerts']:
                report += f"• {alert['message']}\n"
        
        if status['rebalance_plan']:
            plan = status['rebalance_plan']
            if plan['deposits']:
                report += "\n💳 **Нужно пополнить:**\n"
                for dep in plan['deposits']:
                    report += f"• {dep['bookmaker']}: {dep['amount']}₽\n"
            
            if plan['withdrawals']:
                report += "\n💸 **Можно вывести:**\n"
                for wd in plan['withdrawals']:
                    report += f"• {wd['bookmaker']}: {wd['amount']}₽\n"
        
        return report


# Глобальный контроллер
bonus_hunt_controller = BonusHuntAutoController()
