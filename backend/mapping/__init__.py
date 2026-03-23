"""
Модуль склейки событий (Mapping)
Сопоставление названий команд от разных букмекеров
"""
from .matcher import EventMatcher
from .normalizer import TeamNormalizer

__all__ = ["EventMatcher", "TeamNormalizer"]
