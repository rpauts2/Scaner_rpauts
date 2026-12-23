"""
GHOST IMPERIUM v1.0 - Backend Module
Professional sports betting automation system
"""

__version__ = "1.0.0"
__author__ = "GHOST IMPERIUM Team"
__description__ = "Professional sports betting automation with bonus optimization"

# Import main components for easy access
from .api_server import app, socketio, run_server
from .settings_manager import settings_manager
from .config import load_config

# Import bonus system
from .bonus import (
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
    BonusSession,
    bonus_bp,
    register_bonus_api
)

__all__ = [
    # Core
    "app",
    "socketio", 
    "run_server",
    "settings_manager",
    "load_config",
    
    # Bonus System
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
    "register_bonus_api",
    
    # Metadata
    "__version__",
    "__author__",
    "__description__"
]