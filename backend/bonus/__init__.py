"""
GHOST IMPERIUM - Bonus System Module
Оптимизированная система бонусов v5.0
"""

from .optimized_bonus_system import (
    bonus_db,
    bonus_optimizer,
    session_manager,
    BonusDatabase,
    BonusOptimizer,
    BonusSessionManager,
    WageringEngine,
    BonusType,
    BetType,
    WageringStatus,
    BookmakerBonus,
    BonusSession
)

from .bonus_api import bonus_bp, register_bonus_api

__version__ = "5.0.0"
__all__ = [
    "bonus_db",
    "bonus_optimizer", 
    "session_manager",
    "BonusDatabase",
    "BonusOptimizer",
    "BonusSessionManager",
    "WageringEngine",
    "BonusType",
    "BetType", 
    "WageringStatus",
    "BookmakerBonus",
    "BonusSession",
    "bonus_bp",
    "register_bonus_api"
]