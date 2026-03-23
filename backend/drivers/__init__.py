"""
Drivers Module
Драйверы для всех букмекеров
"""
from .base_driver import BaseBookmakerDriver, register_driver, get_driver, DRIVER_REGISTRY
from .marathon_smart_driver import MarathonSmartDriver

__all__ = [
    "BaseBookmakerDriver",
    "register_driver",
    "get_driver",
    "DRIVER_REGISTRY",
    "MarathonSmartDriver"
]
