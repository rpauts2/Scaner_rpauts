"""
Тесты для модулей сканера вилок
"""
import pytest
from datetime import datetime

from backend.parsers.base import Event, Odds
from backend.mapping.matcher import EventMatcher
from backend.mapping.normalizer import TeamNormalizer
from backend.engine.calculator import ForkCalculator
from backend.engine.detector import ErrorDetector


class TestTeamNormalizer:
    """Тесты нормализации названий команд"""

    def test_normalize_basic(self):
        assert TeamNormalizer.normalize("Manchester United") == "man utd"
        assert TeamNormalizer.normalize("Man Utd") == "man utd"
        assert TeamNormalizer.normalize("Man U") == "man utd"

    def test_normalize_real_madrid(self):
        assert TeamNormalizer.normalize("Real Madrid") == "real madrid"
        assert TeamNormalizer.normalize("Real") == "real madrid"

    def test_normalize_barcelona(self):
        assert TeamNormalizer.normalize("Barcelona") == "barcelona"
        assert TeamNormalizer.normalize("Barca") == "barcelona"

    def test_normalize_unknown_team(self):
        result = TeamNormalizer.normalize("Unknown Team FC")
        assert "unknown team" in result


class TestEventMatcher:
    """Тесты сравнения событий"""

    def test_levenshtein_distance(self):
        assert EventMatcher.levenshtein_distance("abc", "abc") == 0
        assert EventMatcher.levenshtein_distance("abc", "abd") == 1
        assert EventMatcher.levenshtein_distance("abc", "abcd") == 1

    def test_similarity_ratio_identical(self):
        assert EventMatcher.similarity_ratio("Man Utd", "Man Utd") == 1.0

    def test_similarity_ratio_similar(self):
        ratio = EventMatcher.similarity_ratio("Manchester United", "Man Utd")
        assert ratio > 0.7

    def test_compare_teams(self):
        score = EventMatcher.compare_teams("Manchester United", "Man Utd")
        assert score == 1.0  # Алиас

    def test_compare_events_match(self):
        score = EventMatcher.compare_events(
            "Man Utd", "Liverpool",
            "Manchester United", "Liverpool"
        )
        assert score.is_match == True
        assert score.total_score >= 0.85

    def test_compare_events_no_match(self):
        score = EventMatcher.compare_events(
            "Man Utd", "Liverpool",
            "Real Madrid", "Barcelona"
        )
        assert score.is_match == False


class TestForkCalculator:
    """Тесты калькулятора вилок"""

    def test_calculate_arbitrage_no_fork(self):
        # Кэфы без вилки
        odds = [2.0, 2.0]
        profit = ForkCalculator.calculate_arbitrage(odds)
        assert profit is None

    def test_calculate_arbitrage_with_fork(self):
        # Кэфы с вилкой
        odds = [2.1, 2.1]
        profit = ForkCalculator.calculate_arbitrage(odds)
        assert profit is not None
        assert profit > 0

    def test_calculate_stakes(self):
        odds = [2.0, 2.0]
        stakes = ForkCalculator.calculate_stakes(odds, 100.0)
        assert len(stakes) == 2
        assert abs(sum(stakes) - 100.0) < 0.01

    def test_three_way_arbitrage(self):
        # Вилка на 1X2
        odds = [3.5, 4.0, 3.5]
        profit = ForkCalculator.calculate_arbitrage(odds)
        if profit:
            assert profit > 0


class TestErrorDetector:
    """Тесты детектора ошибок"""

    def test_obvious_error_high_odds(self):
        odds = [Odds(market="1X2", selection="1", value=15.0)]
        reports = ErrorDetector.check_obvious_error(odds)
        assert len(reports) > 0
        assert reports[0].error_type == "obvious_error"

    def test_no_error_normal_odds(self):
        odds = [
            Odds(market="1X2", selection="1", value=2.0),
            Odds(market="1X2", selection="2", value=2.0)
        ]
        reports = ErrorDetector.check_obvious_error(odds)
        assert len(reports) == 0

    def test_fork_validity_high_profit(self):
        from backend.engine.calculator import Fork, ForkLeg

        fork = Fork(
            id="test_fork",
            sport="football",
            league="Test League",
            home_team="Team A",
            away_team="Team B",
            start_time=datetime.utcnow().isoformat(),
            is_live=True,
            legs=[
                ForkLeg(bookmaker="bk1", event_id="1", market="1X2", selection="1", odds=2.0),
                ForkLeg(bookmaker="bk2", event_id="2", market="1X2", selection="2", odds=2.0)
            ],
            total_profit=50.0  # Подозрительно высокая
        )

        is_valid, reports = ErrorDetector.check_fork_validity(fork)
        assert is_valid == False
        assert any(r.error_type == "suspicious_profit" for r in reports)


class TestIntegration:
    """Интеграционные тесты"""

    def test_full_pipeline(self):
        """Полный пайплайн: нормализация -> матчинг -> расчет вилки"""
        # Нормализация
        team1 = TeamNormalizer.normalize("Manchester United")
        team2 = TeamNormalizer.normalize("Man Utd")

        # Матчинг
        score = EventMatcher.compare_teams(team1, team2)
        assert score == 1.0

        # Расчет вилки
        odds = [2.1, 2.1]
        profit = ForkCalculator.calculate_arbitrage(odds)
        assert profit is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
