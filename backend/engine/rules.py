"""
Проверка правил букмекеров
Учет различий в правилах разных БК
"""
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum
from loguru import logger


class SportType(Enum):
    """Виды спорта"""
    FOOTBALL = "football"
    TENNIS = "tennis"
    BASKETBALL = "basketball"
    HOCKEY = "hockey"
    VOLLEYBALL = "volleyball"


@dataclass
class RuleInfo:
    """Информация о правиле"""
    name: str
    description: str
    affects_markets: List[str]  # Какие рынки затрагивает
    risk_level: str  # low, medium, high


@dataclass
class BookmakerRules:
    """Правила букмекера"""
    bookmaker: str
    sport_rules: Dict[SportType, Dict[str, any]]
    settlement_rules: Dict[str, str]  # Правила расчета


class RulesChecker:
    """Проверка правил букмекеров"""

    # Правила для разных видов спорта
    SPORT_RULES = {
        SportType.FOOTBALL: {
            "extra_time": "Учитывается ли дополнительное время",
            "penalties": "Учитываются ли пенальти",
            "abandoned_match": "Правила при прерывании матча"
        },
        SportType.TENNIS: {
            "retirement": "Правила при снятии игрока",
            "surface_change": "Смена покрытия корта"
        },
        SportType.BASKETBALL: {
            "overtime": "Учитывается ли овертайм"
        },
        SportType.HOCKEY: {
            "overtime": "Учитывается ли овертайм",
            "shootout": "Учитываются ли буллиты"
        }
    }

    # Правила букмекеров (пример)
    BOOKMAKER_RULES: Dict[str, BookmakerRules] = {
        "pinnacle": BookmakerRules(
            bookmaker="pinnacle",
            sport_rules={
                SportType.FOOTBALL: {
                    "extra_time": False,  # Только основное время
                    "penalties": False,
                    "abandoned_match": "void_if_not_completed"
                },
                SportType.TENNIS: {
                    "retirement": "completed_if_one_set"  # Если сыгран хотя бы 1 сет
                }
            },
            settlement_rules={
                "1X2": "regulation_time_only",
                "Total": "regulation_time_only",
                "Handicap": "regulation_time_only"
            }
        ),
        "marathon": BookmakerRules(
            bookmaker="marathon",
            sport_rules={
                SportType.FOOTBALL: {
                    "extra_time": False,
                    "penalties": False,
                    "abandoned_match": "void_if_90min_not_completed"
                },
                SportType.TENNIS: {
                    "retirement": "void_if_not_completed"  # Возврат при снятии
                }
            },
            settlement_rules={
                "1X2": "regulation_time_only",
                "Total": "including_overtime",
                "Handicap": "regulation_time_only"
            }
        ),
        "fonbet": BookmakerRules(
            bookmaker="fonbet",
            sport_rules={
                SportType.FOOTBALL: {
                    "extra_time": False,
                    "penalties": False,
                    "abandoned_match": "void_if_not_completed"
                },
                SportType.TENNIS: {
                    "retirement": "void_if_not_completed"
                }
            },
            settlement_rules={
                "1X2": "regulation_time_only",
                "Total": "regulation_time_only",
                "Handicap": "regulation_time_only"
            }
        ),
        "olimp": BookmakerRules(
            bookmaker="olimp",
            sport_rules={
                SportType.FOOTBALL: {
                    "extra_time": False,
                    "penalties": False,
                    "abandoned_match": "void_if_not_completed"
                },
                SportType.TENNIS: {
                    "retirement": "void_if_not_completed"
                }
            },
            settlement_rules={
                "1X2": "regulation_time_only",
                "Total": "regulation_time_only",
                "Handicap": "regulation_time_only"
            }
        )
    }

    @classmethod
    def get_bookmaker_rules(cls, bookmaker: str) -> Optional[BookmakerRules]:
        """Получение правил букмекера"""
        return cls.BOOKMAKER_RULES.get(bookmaker.lower())

    @classmethod
    def check_rules_compatibility(
        cls,
        bookmaker1: str,
        bookmaker2: str,
        sport: SportType,
        market: str
    ) -> Tuple[bool, List[str]]:
        """
        Проверка совместимости правил двух БК

        Args:
            bookmaker1: Первый букмекер
            bookmaker2: Второй букмекер
            sport: Вид спорта
            market: Рынок

        Returns:
            (совместимы, список различий)
        """
        rules1 = cls.get_bookmaker_rules(bookmaker1)
        rules2 = cls.get_bookmaker_rules(bookmaker2)

        if not rules1 or not rules2:
            return True, []  # Если правил нет, считаем совместимыми

        differences = []

        # Проверка правил для вида спорта
        sport_rules1 = rules1.sport_rules.get(sport, {})
        sport_rules2 = rules2.sport_rules.get(sport, {})

        for rule_name, value1 in sport_rules1.items():
            value2 = sport_rules2.get(rule_name)
            if value2 is not None and value1 != value2:
                differences.append(
                    f"Разные правила '{rule_name}': {bookmaker1}={value1}, {bookmaker2}={value2}"
                )

        # Проверка правил для рынка
        market_rule1 = rules1.settlement_rules.get(market)
        market_rule2 = rules2.settlement_rules.get(market)

        if market_rule1 and market_rule2 and market_rule1 != market_rule2:
            differences.append(
                f"Разный расчет рынка '{market}': {bookmaker1}={market_rule1}, {bookmaker2}={market_rule2}"
            )

        is_compatible = len(differences) == 0
        return is_compatible, differences

    @classmethod
    def get_warning_level(
        cls,
        bookmaker1: str,
        bookmaker2: str,
        sport: SportType,
        market: str
    ) -> str:
        """
        Получение уровня предупреждения

        Args:
            bookmaker1: Первый букмекер
            bookmaker2: Второй букмекер
            sport: Вид спорта
            market: Рынок

        Returns:
            Уровень предупреждения (safe, caution, danger)
        """
        is_compatible, differences = cls.check_rules_compatibility(
            bookmaker1, bookmaker2, sport, market
        )

        if is_compatible:
            return "safe"

        # Особо опасные различия
        dangerous_sports = {SportType.TENNIS: ["retirement"]}

        for diff in differences:
            for sport, rules in dangerous_sports.items():
                if sport == sport and any(rule in diff for rule in rules):
                    return "danger"

        if len(differences) > 2:
            return "danger"

        return "caution"

    @classmethod
    def generate_warning_message(
        cls,
        bookmaker1: str,
        bookmaker2: str,
        sport: SportType,
        market: str
    ) -> str:
        """Генерация сообщения предупреждения"""
        level = cls.get_warning_level(bookmaker1, bookmaker2, sport, market)
        is_compatible, differences = cls.check_rules_compatibility(
            bookmaker1, bookmaker2, sport, market
        )

        if level == "safe":
            return "Правила совместимы ✓"

        if level == "danger":
            return f"⚠️ ОПАСНО: Разные правила! {'; '.join(differences)}"

        return f"⚡ Внимание: Различия в правилах: {'; '.join(differences)}"

    @classmethod
    def is_safe_pair(
        cls,
        bookmaker1: str,
        bookmaker2: str,
        sport: SportType = SportType.FOOTBALL
    ) -> bool:
        """
        Проверка безопасности пары БК

        Args:
            bookmaker1: Первый букмекер
            bookmaker2: Второй букмекер
            sport: Вид спорта

        Returns:
            Безопасна ли пара
        """
        level = cls.get_warning_level(bookmaker1, bookmaker2, sport, "1X2")
        return level != "danger"

    @classmethod
    def get_all_safe_pairs(cls, bookmakers: List[str]) -> List[Tuple[str, str]]:
        """Получение всех безопасных пар БК"""
        safe_pairs = []

        for i, bk1 in enumerate(bookmakers):
            for bk2 in bookmakers[i+1:]:
                if cls.is_safe_pair(bk1, bk2):
                    safe_pairs.append((bk1, bk2))

        return safe_pairs


# Helper для импорта
from typing import Tuple
