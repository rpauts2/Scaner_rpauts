"""
Детектор ошибок и подозрительных вилок
Отсеивание «очепяток» букмекеров
"""
from typing import List, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

from ..parsers.base import Event, Odds
from .calculator import Fork


@dataclass
class ErrorReport:
    """Отчет об ошибке"""
    error_type: str  # Тип ошибки
    severity: str  # critical, warning, info
    description: str  # Описание
    affected_events: List[str]  # Затронутые события
    recommendation: str  # Рекомендация


class ErrorDetector:
    """Детектор ошибок букмекеров"""

    # Пороги для детекции
    ODDS_ERROR_THRESHOLD = 10.0  # Кэф > 10 — подозрительно
    ODDS_DROP_THRESHOLD = 0.5  # Резкое падение кэфа
    ODDS_JUMP_THRESHOLD = 5.0  # Резкий скачок кэфа

    # Исторические данные для сравнения
    _historical_odds: dict = {}

    @classmethod
    def check_obvious_error(cls, odds: List[Odds]) -> List[ErrorReport]:
        """
        Проверка на очевидные ошибки (очепятки)

        Args:
            odds: Список коэффициентов

        Returns:
            Список отчетов об ошибках
        """
        reports = []

        for odd in odds:
            # Проверка на аномально высокий кэф
            if odd.value > cls.ODDS_ERROR_THRESHOLD:
                reports.append(ErrorReport(
                    error_type="obvious_error",
                    severity="critical",
                    description=f"Аномально высокий коэффициент: {odd.value}",
                    affected_events=[odd.market],
                    recommendation="Пропустить эту вилку — возможен возврат ставки"
                ))

            # Проверка на аномально низкий кэф (меньше 1.01)
            if odd.value < 1.01:
                reports.append(ErrorReport(
                    error_type="invalid_odds",
                    severity="warning",
                    description=f"Подозрительно низкий коэффициент: {odd.value}",
                    affected_events=[odd.market],
                    recommendation="Проверить актуальность данных"
                ))

        return reports

    @classmethod
    def check_odds_movement(
        cls,
        bookmaker: str,
        event_id: str,
        current_odds: List[Odds]
    ) -> List[ErrorReport]:
        """
        Проверка движения коэффициентов

        Args:
            bookmaker: Букмекер
            event_id: ID события
            current_odds: Текущие коэффициенты

        Returns:
            Список отчетов
        """
        reports = []
        key = f"{bookmaker}:{event_id}"

        if key in cls._historical_odds:
            historical = cls._historical_odds[key]

            for curr in current_odds:
                for hist in historical:
                    if curr.market == hist.market and curr.selection == hist.selection:
                        # Резкое изменение
                        diff = abs(curr.value - hist.value)
                        ratio = curr.value / hist.value if hist.value > 0 else 0

                        if ratio > cls.ODDS_JUMP_THRESHOLD or ratio < 1/cls.ODDS_JUMP_THRESHOLD:
                            reports.append(ErrorReport(
                                error_type="sharp_movement",
                                severity="warning",
                                description=f"Резкий скачок кэфа: {hist.value} -> {curr.value}",
                                affected_events=[curr.market],
                                recommendation="Возможна ошибка или инсайд"
                            ))

        # Сохраняем в историю
        cls._historical_odds[key] = current_odds

        return reports

    @classmethod
    def check_fork_validity(cls, fork: Fork) -> Tuple[bool, List[ErrorReport]]:
        """
        Проверка вилки на валидность

        Args:
            fork: Вилка для проверки

        Returns:
            (валидна, список отчетов)
        """
        reports = []
        is_valid = True

        # Проверка на аномальную доходность
        if fork.total_profit > cls.ODDS_ERROR_THRESHOLD:
            reports.append(ErrorReport(
                error_type="suspicious_profit",
                severity="critical",
                description=f"Подозрительно высокая доходность: {fork.total_profit:.2f}%",
                affected_events=[fork.id],
                recommendation="Высокий риск — букмекеры могут отменить ставки"
            ))
            is_valid = False

        # Проверка каждой ноги
        for leg in fork.legs:
            if leg.odds > cls.ODDS_ERROR_THRESHOLD:
                reports.append(ErrorReport(
                    error_type="high_odds_leg",
                    severity="warning",
                    description=f"Нога с аномальным кэфом: {leg.odds}",
                    affected_events=[leg.event_id],
                    recommendation="Проверить эту БК"
                ))

        # Проверка на инверсию (если кэфы слишком близки)
        if len(fork.legs) >= 2:
            odds_list = [leg.odds for leg in fork.legs]
            if max(odds_list) / min(odds_list) < 1.05:
                reports.append(ErrorReport(
                    error_type="inverted_fork",
                    severity="warning",
                    description="Кэфы слишком близки — возможна инверсия",
                    affected_events=[fork.id],
                    recommendation="Перепроверить расчеты"
                ))

        return is_valid, reports

    @classmethod
    def check_bookmaker_reliability(
        cls,
        bookmaker: str,
        recent_errors: int = 0
    ) -> float:
        """
        Проверка надежности букмекера

        Args:
            bookmaker: Название БК
            recent_errors: Количество недавних ошибок

        Returns:
            Коэффициент надежности (0.0 - 1.0)
        """
        # Базовые рейтинги БК
        reliability_scores = {
            "pinnacle": 1.0,
            "marathon": 0.9,
            "fonbet": 0.85,
            "olimp": 0.85,
            "sbobet": 0.95,
        }

        base_score = reliability_scores.get(bookmaker.lower(), 0.7)

        # Снижаем за ошибки
        error_penalty = recent_errors * 0.05

        return max(0.0, min(1.0, base_score - error_penalty))

    @classmethod
    def filter_safe_forks(cls, forks: List[Fork]) -> List[Fork]:
        """
        Фильтрация безопасных вилок

        Args:
            forks: Список вилок

        Returns:
            Список безопасных вилок
        """
        safe_forks = []

        for fork in forks:
            is_valid, reports = cls.check_fork_validity(fork)

            # Пропускаем вилки с критическими ошибками
            critical_reports = [r for r in reports if r.severity == "critical"]
            if critical_reports:
                logger.warning(f"Вилка {fork.id} отклонена: {len(critical_reports)} критических ошибок")
                continue

            # Добавляем предупреждения в вилку
            warning_reports = [r for r in reports if r.severity == "warning"]
            if warning_reports:
                fork.warning = "; ".join(r.description for r in warning_reports)
                fork.confidence *= 0.8  # Снижаем уверенность

            safe_forks.append(fork)

        return safe_forks

    @classmethod
    def clear_history(cls):
        """Очистка истории"""
        cls._historical_odds.clear()
        logger.info("История детектора ошибок очищена")
