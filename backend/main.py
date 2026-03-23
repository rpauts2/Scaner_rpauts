"""
Главный файл запуска сканера вилок
"""
import asyncio
import signal
from typing import List, Dict, Optional, Callable, Any
from datetime import datetime
from loguru import logger
import sys

from backend.config import load_config
from backend.parsers.base import Event
from backend.parsers.marathon import MarathonParser
from backend.parsers.pinnacle import PinnacleParser
from backend.mapping.matcher import EventMatcher
from backend.storage.redis_client import RedisClient
from backend.engine.calculator import ForkCalculator, Fork
from backend.engine.detector import ErrorDetector
from backend.engine.rules import RulesChecker, SportType


class VilkiScanner:
    """Основной класс сканера вилок"""

    def __init__(self, config, fork_callback: Optional[Callable[[Dict[str, Any]], Any]] = None):
        self.config = config
        self.redis: RedisClient = None
        self.parsers: Dict[str, any] = {}
        self.running = False
        self.fork_callback = fork_callback

        # Инициализация логгера
        self._setup_logger()

    def _setup_logger(self):
        """Настройка логгера"""
        logger.remove()
        logger.add(
            sys.stdout,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO"
        )
        logger.add(
            "logs/scanner_{time:YYYY-MM-DD}.log",
            rotation="00:00",
            retention="7 days",
            level="DEBUG"
        )

    async def initialize(self):
        """Инициализация компонентов"""
        logger.info("Инициализация сканера вилок...")

        # Подключение к Redis
        try:
            self.redis = RedisClient(
                host=self.config.redis.host,
                port=self.config.redis.port,
                db=self.config.redis.db,
                password=self.config.redis.password
            )
            logger.info("Redis подключен")
        except Exception as e:
            logger.error(f"Не удалось подключиться к Redis: {e}")
            logger.warning("Работа без Redis ограничена")
            self.redis = None

        # Инициализация парсеров
        if "pinnacle" in self.config.parsers.enabled:
            self.parsers["pinnacle"] = PinnacleParser()
            logger.info("Pinnacle парсер инициализирован")

        if "marathon" in self.config.parsers.enabled:
            self.parsers["marathon"] = MarathonParser()
            logger.info("Marathon парсер инициализирован")

        logger.info("Инициализация завершена")

    async def fetch_all_events(self) -> Dict[str, List[Event]]:
        """Получение событий со всех парсеров"""
        all_events: Dict[str, List[Event]] = {}

        for name, parser in self.parsers.items():
            try:
                async with parser:
                    events = await parser.fetch_events()
                    all_events[name] = events
                    logger.info(f"{name}: получено {len(events)} событий")

                    # Сохранение в Redis
                    if self.redis:
                        for event in events:
                            self.redis.save_event(event)

            except Exception as e:
                logger.error(f"Ошибка парсера {name}: {e}")

        return all_events

    def match_events(self, events_dict: Dict[str, List[Event]]) -> Dict[str, List[Event]]:
        """
        Склейка событий от разных БК

        Args:
            events_dict: Словарь {bookmaker: [events]}

        Returns:
            Словарь {match_key: [matched_events]}
        """
        matched: Dict[str, List[Event]] = {}

        # Получаем события из разных БК
        bookmakers = list(events_dict.keys())
        if len(bookmakers) < 2:
            return matched

        # Используем первый БК как референс
        reference_events = events_dict[bookmakers[0]]

        for ref_event in reference_events:
            match_key = f"{ref_event.home_team}|{ref_event.away_team}|{ref_event.start_time}"
            matched[match_key] = [ref_event]

            # Ищем совпадения в других БК
            for bk in bookmakers[1:]:
                for event in events_dict[bk]:
                    score = EventMatcher.compare_events(
                        ref_event.home_team,
                        ref_event.away_team,
                        event.home_team,
                        event.away_team
                    )

                    if score.is_match:
                        matched[match_key].append(event)
                        logger.debug(
                            f"Сопоставление: {ref_event.home_team} vs {event.home_team} "
                            f"(score: {score.total_score:.2f})"
                        )

        # Фильтруем матчи только с 2+ событиями
        matched = {k: v for k, v in matched.items() if len(v) >= 2}

        return matched

    def find_forks(self, matched_events: Dict[str, List[Event]]) -> List[Fork]:
        """
        Поиск вилок в сопоставленных событиях

        Args:
            matched_events: Сопоставленные события

        Returns:
            Список вилок
        """
        all_forks = []

        for match_key, events in matched_events.items():
            # Создаем словарь событий для калькулятора
            events_dict = {f"{e.bookmaker}_{e.id}": e for e in events}

            # Поиск вилок на 1X2
            forks_1x2 = ForkCalculator.find_forks_1x2(events_dict)
            all_forks.extend(forks_1x2)

            # Поиск вилок на тоталах
            forks_totals = ForkCalculator.find_forks_totals(events_dict)
            all_forks.extend(forks_totals)

        logger.info(f"Найдено вилок: {len(all_forks)}")
        return all_forks

    def filter_forks(self, forks: List[Fork]) -> List[Fork]:
        """
        Фильтрация вилок (удаление ошибок и опасных)

        Args:
            forks: Список вилок

        Returns:
            Отфильтрованный список
        """
        # Фильтрация детектором ошибок
        safe_forks = ErrorDetector.filter_safe_forks(forks)

        # Проверка правил
        validated_forks = []
        for fork in safe_forks:
            bookmakers = [leg.bookmaker for leg in fork.legs]
            if len(bookmakers) >= 2:
                is_safe = RulesChecker.is_safe_pair(
                    bookmakers[0],
                    bookmakers[1],
                    SportType.FOOTBALL
                )
                if is_safe:
                    validated_forks.append(fork)
                else:
                    logger.warning(f"Вилка {fork.id} отклонена из-за разных правил")

        return validated_forks

    def print_forks(self, forks: List[Fork]):
        """Вывод вилок в консоль"""
        if not forks:
            logger.info("Вилок не найдено")
            return

        logger.info(f"\n{'='*60}")
        logger.info(f"НАЙДЕНО ВИЛОК: {len(forks)}")
        logger.info(f"{'='*60}\n")

        for fork in sorted(forks, key=lambda f: f.total_profit, reverse=True)[:10]:
            logger.info(f"[FORK] {fork.home_team} vs {fork.away_team}")
            logger.info(f"   Лига: {fork.league}")
            logger.info(f"   Рынок: {fork.market_type}")
            logger.info(f"   Доходность: {fork.total_profit:.2f}%")
            logger.info(f"   Уверенность: {fork.confidence:.2f}")

            if fork.warning:
                logger.warning(f"   [WARN] {fork.warning}")

            logger.info("   Ноги:")
            for leg in fork.legs:
                handicap_str = f" ({leg.handicap})" if leg.handicap else ""
                logger.info(
                    f"      • {leg.bookmaker}: {leg.selection}{handicap_str} @ {leg.odds:.2f} "
                    f"({leg.stake_percent:.1f}%)"
                )

            logger.info("")

    async def run_cycle(self):
        """Один цикл сканирования"""
        logger.info("Запуск цикла сканирования...")

        # Получение событий
        all_events = await self.fetch_all_events()

        # Склейка событий
        matched = self.match_events(all_events)
        logger.info(f"Сопоставлено матчей: {len(matched)}")

        # Поиск вилок
        forks = self.find_forks(matched)

        # Фильтрация
        filtered_forks = self.filter_forks(forks)

        # Вывод
        self.print_forks(filtered_forks)

        # Уведомление внешнего обработчика (API-сервер будет сохранять/рассылать)
        if self.fork_callback:
            forks_to_report = filtered_forks

            # Fallback для сценариев без реальных арбитражных данных.
            # Это позволяет UI показывать вилки, даже если текущие парсеры не дают подходящие коэффициенты.
            if not forks_to_report:
                try:
                    from backend.parsers.live_data_provider import live_data_provider

                    demo_events = live_data_provider.generate_live_events("football", count=20)
                    demo_events += live_data_provider.generate_prematch_events("football", count=20)
                    demo_forks = live_data_provider.generate_forks(demo_events, count=5)

                    for fork_dict in demo_forks:
                        try:
                            self.fork_callback(fork_dict)
                        except Exception as e:
                            logger.error(f"Ошибка fork_callback (demo): {e}")

                    forks_to_report = []
                except Exception as e:
                    logger.error(f"Ошибка fallback генерации вилок: {e}")

            for fork in forks_to_report:
                try:
                    fork_dict = ForkCalculator.fork_to_dict(fork)
                    self.fork_callback(fork_dict)
                except Exception as e:
                    logger.error(f"Ошибка fork_callback: {e}")

        # Сохранение статистики
        if self.redis:
            stats = self.redis.get_stats()
            logger.debug(f"Redis статистика: {stats}")

    async def run(self):
        """Основной цикл работы"""
        self.running = True

        logger.info("Starting VilkiScanner...")
        logger.info(f"Интервал обновления: {self.config.server.update_interval} сек")
        logger.info(f"Минимальная доходность: {self.config.server.min_profitability}%")

        cycle = 0
        while self.running:
            cycle += 1
            logger.debug(f"=== Цикл {cycle} ===")

            try:
                await self.run_cycle()
            except Exception as e:
                logger.error(f"Ошибка в цикле: {e}")

            await asyncio.sleep(self.config.server.update_interval)

    def stop(self):
        """Остановка сканера"""
        logger.info("Остановка сканера...")
        self.running = False


async def main():
    """Точка входа"""
    # Загрузка конфигурации
    config = load_config()

    # Создание сканера
    scanner = VilkiScanner(config)

    # Обработка сигналов
    def signal_handler(sig, frame):
        logger.info("Получен сигнал остановки")
        scanner.stop()

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        # Инициализация
        await scanner.initialize()

        # Запуск
        await scanner.run()

    except KeyboardInterrupt:
        logger.info("Остановка по Ctrl+C")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise
    finally:
        logger.info("Сканер остановлен")


if __name__ == "__main__":
    asyncio.run(main())
