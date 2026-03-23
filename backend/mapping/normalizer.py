"""
Нормализация названий команд
Приведение к единому формату для сравнения
"""
import re
from typing import List, Dict


class TeamNormalizer:
    """Нормализация названий команд"""

    # Словарь замен для популярных команд
    TEAM_ALIASES: Dict[str, str] = {
        # Футбол
        "manchester united": "man utd",
        "man utd": "man utd",
        "man u": "man utd",
        "red devils": "man utd",

        "manchester city": "man city",
        "man city": "man city",
        "citizens": "man city",

        "liverpool": "liverpool",
        "lfc": "liverpool",
        "reds": "liverpool",

        "chelsea": "chelsea",
        "chelski": "chelsea",
        "blues": "chelsea",

        "arsenal": "arsenal",
        "gunners": "arsenal",
        "afc": "arsenal",

        "tottenham": "tottenham",
        "spurs": "tottenham",
        "thfc": "tottenham",

        "real madrid": "real madrid",
        "real": "real madrid",
        "merengues": "real madrid",

        "barcelona": "barcelona",
        "barca": "barcelona",
        "fcb": "barcelona",

        "bayern munich": "bayern",
        "bayern": "bayern",
        "fcbayern": "bayern",

        "psg": "psg",
        "paris saint-germain": "psg",
        "paris": "psg",

        "juventus": "juventus",
        "juve": "juventus",

        "ac milan": "milan",
        "milan": "milan",

        "inter": "inter",
        "inter milan": "inter",
    }

    # Стоп-слова для очистки
    STOP_WORDS = [
        "fc", "cf", "sc", "sk", "ac", "hc", "ik", "fk",
        "club", "sporting", "united", "city", "real", "sport"
    ]

    @classmethod
    def normalize(cls, team_name: str) -> str:
        """
        Нормализация названия команды

        Args:
            team_name: Исходное название

        Returns:
            Нормализованное название
        """
        if not team_name:
            return ""

        # Приведение к нижнему регистру
        normalized = team_name.lower().strip()

        # Удаление специальных символов
        normalized = re.sub(r'[^\w\s-]', '', normalized)

        # Удаление лишних пробелов
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        # Применение известных алиасов
        normalized = cls.TEAM_ALIASES.get(normalized, normalized)

        return normalized

    @classmethod
    def get_canonical_name(cls, team_name: str) -> str:
        """
        Получение канонического названия команды

        Args:
            team_name: Исходное название

        Returns:
            Каноническое название
        """
        normalized = cls.normalize(team_name)
        return cls.TEAM_ALIASES.get(normalized, normalized)

    @classmethod
    def extract_keywords(cls, team_name: str) -> List[str]:
        """
        Извлечение ключевых слов из названия

        Args:
            team_name: Исходное название

        Returns:
            Список ключевых слов
        """
        normalized = cls.normalize(team_name)
        words = normalized.split()

        # Удаление стоп-слов
        keywords = [w for w in words if w not in cls.STOP_WORDS]

        return keywords

    @classmethod
    def add_alias(cls, alias: str, canonical: str):
        """
        Добавление нового алиаса

        Args:
            alias: Вариант названия
            canonical: Каноническое название
        """
        cls.TEAM_ALIASES[alias.lower()] = canonical.lower()
