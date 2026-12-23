"""
Математический движок
"""
from .calculator import ForkCalculator, Fork
from .detector import ErrorDetector
from .rules import RulesChecker
from .middles import MiddlesFinder, Middle
from .express_pro import (
    ExpressProFinder,
    ExpressChain,
    ChainEvent,
    HedgeCalculation,
    express_pro_finder
)
from .auto_betting import (
    AutoBettingEngine,
    AutoBettingConfig,
    BetStatus,
    BetType,
    BetLeg,
    BetSlip,
    auto_betting_engine
)

__all__ = [
    "ForkCalculator",
    "Fork",
    "ErrorDetector",
    "RulesChecker",
    "MiddlesFinder",
    "Middle",
    "ExpressProFinder",
    "ExpressChain",
    "ChainEvent",
    "HedgeCalculation",
    "express_pro_finder",
    "AutoBettingEngine",
    "AutoBettingConfig",
    "BetStatus",
    "BetType",
    "BetLeg",
    "BetSlip",
    "auto_betting_engine"
]
