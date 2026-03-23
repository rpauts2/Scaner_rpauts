"""
Mapping Module - Склейка событий
Нечеткое сравнение названий команд
"""
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from loguru import logger
from .normalizer import TeamNormalizer


@dataclass
class MatchScore:
    """Результат сравнения двух событий"""
    home_score: float  # Точность совпадения домашней команды
    away_score: float  # Точность совпадения гостевой команды
    total_score: float  # Общий скор
    is_match: bool  # Это одно и то же событие?


class EventMatcher:
    """
    Матчер событий — нечеткое сравнение команд
    Использует расстояние Левенштейна и эвристики
    """

    # Порог совпадения для считания событий одинаковыми
    MATCH_THRESHOLD = 0.85

    # Порог для высокой уверенности
    HIGH_CONFIDENCE_THRESHOLD = 0.95

    @classmethod
    def levenshtein_distance(cls, s1: str, s2: str) -> int:
        """Вычисление расстояния Левенштейна между строками"""
        if len(s1) < len(s2):
            return cls.levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    @classmethod
    def similarity_ratio(cls, s1: str, s2: str) -> float:
        """Вычисление коэффициента схожести строк (0.0 - 1.0)"""
        if not s1 or not s2:
            return 0.0

        s1_norm = TeamNormalizer.normalize(s1)
        s2_norm = TeamNormalizer.normalize(s2)

        if s1_norm == s2_norm:
            return 1.0

        distance = cls.levenshtein_distance(s1_norm, s2_norm)
        max_len = max(len(s1_norm), len(s2_norm))

        if max_len == 0:
            return 1.0

        ratio = 1.0 - (distance / max_len)
        return ratio

    @classmethod
    def keyword_match(cls, s1: str, s2: str) -> float:
        """Сравнение по ключевым словам"""
        keywords1 = TeamNormalizer.extract_keywords(s1)
        keywords2 = TeamNormalizer.extract_keywords(s2)

        if not keywords1 or not keywords2:
            return 0.0

        # Подсчет совпадений
        matches = sum(1 for k1 in keywords1 for k2 in keywords2 if k1 == k2)
        total = max(len(keywords1), len(keywords2))

        return matches / total if total > 0 else 0.0

    @classmethod
    def compare_teams(cls, team1: str, team2: str) -> float:
        """Сравнение двух названий команд"""
        # Нормализация
        norm1 = TeamNormalizer.normalize(team1)
        norm2 = TeamNormalizer.normalize(team2)

        # Прямое совпадение
        if norm1 == norm2:
            return 1.0

        # Проверка через канонические имена
        canon1 = TeamNormalizer.get_canonical_name(team1)
        canon2 = TeamNormalizer.get_canonical_name(team2)

        if canon1 == canon2:
            return 1.0

        # Levenshtein similarity
        lev_score = cls.similarity_ratio(norm1, norm2)

        # Keyword matching
        keyword_score = cls.keyword_match(team1, team2)

        # Комбинированный скор (взвешенное среднее)
        combined_score = 0.6 * lev_score + 0.4 * keyword_score

        return combined_score

    @classmethod
    def compare_events(
        cls,
        home1: str,
        away1: str,
        home2: str,
        away2: str
    ) -> MatchScore:
        """Сравнение двух событий"""
        # Прямое сравнение (home vs home, away vs away)
        home_score = cls.compare_teams(home1, home2)
        away_score = cls.compare_teams(away1, away2)

        # Обратное сравнение (на случай если команды перепутаны)
        home_score_rev = cls.compare_teams(home1, away2)
        away_score_rev = cls.compare_teams(away1, home2)

        # Выбираем лучший вариант
        direct_score = (home_score + away_score) / 2
        reverse_score = (home_score_rev + away_score_rev) / 2

        if reverse_score > direct_score:
            home_score, away_score = home_score_rev, away_score_rev
            total_score = reverse_score
        else:
            total_score = direct_score

        is_match = total_score >= cls.MATCH_THRESHOLD

        return MatchScore(
            home_score=home_score,
            away_score=away_score,
            total_score=total_score,
            is_match=is_match
        )

    @classmethod
    def find_match(
        cls,
        target_home: str,
        target_away: str,
        candidates: List[Tuple[str, str, any]]
    ) -> Optional[Tuple[str, str, any, float]]:
        """Поиск совпадения среди кандидатов"""
        best_match = None
        best_score = 0.0

        for home, away, data in candidates:
            score = cls.compare_events(target_home, target_away, home, away)

            if score.total_score > best_score and score.total_score >= cls.MATCH_THRESHOLD:
                best_score = score.total_score
                best_match = (home, away, data, best_score)

        return best_match

    @classmethod
    def build_mapping(
        cls,
        events1: List[Dict],
        events2: List[Dict]
    ) -> Dict[str, str]:
        """Построение маппинга между событиями двух БК"""
        mapping = {}

        for event1 in events1:
            candidates = [
                (e["home_team"], e["away_team"], e["id"])
                for e in events2
            ]

            match = cls.find_match(
                event1["home_team"],
                event1["away_team"],
                candidates
            )

            if match:
                mapping[event1["id"]] = match[2]
                logger.debug(
                    f"Сопоставление: {event1['home_team']} vs {event1['away_team']} "
                    f"<-> {match[0]} vs {match[1]} ({match[3]:.2f})"
                )

        return mapping


# Глобальные объекты
team_normalizer = TeamNormalizer()
event_matcher = EventMatcher()
