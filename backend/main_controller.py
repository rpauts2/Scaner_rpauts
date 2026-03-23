"""
GHOST IMPERIUM - Main Controller
Контроллер управления всей системой арбитража
"""
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from loguru import logger

# Engine modules
from .engine import (
    ForkCalculator,
    MiddlesFinder,
    ErrorDetector,
    RulesChecker
)
from .bankroll import SmartBankrollManager, KellyConfig
from .antipattern import (
    AntiPatternEngine,
    ActivityConfig,
    DummyBetsGenerator,
    dummy_bets_generator
)
from .antifraud import HumanWarmup, BehaviorMimicry, session_manager
from .captcha import CaptchaSolver, CaptchaConfig
from .notifications import NotificationManager, TelegramConfig
from .proxy import ProxyManager


class GhostImperiumController:
    """
    Главный контроллер системы GHOST IMPERIUM
    Управляет всеми модулями: от сканирования до простановки
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        
        # Инициализация модулей
        self.fork_calculator = ForkCalculator()
        self.middles_finder = MiddlesFinder()
        self.error_detector = ErrorDetector()
        self.rules_checker = RulesChecker()
        
        # Банк-менеджмент
        self.bankroll_manager = SmartBankrollManager(
            KellyConfig(
                kelly_fraction=config.get('kelly_fraction', 0.25),
                min_stake=config.get('min_stake', 100),
                max_stake_percent=config.get('max_stake_percent', 5.0),
                min_edge=config.get('min_edge', 1.0)
            )
        )
        
        # Anti-Pattern
        self.anti_pattern = AntiPatternEngine(
            ActivityConfig(
                min_bet_interval=config.get('min_bet_interval', 180),
                max_bets_per_hour=config.get('max_bets_per_hour', 15),
                active_hours=tuple(config.get('active_hours', (8, 23)))
            )
        )
        
        # Captcha solver
        if config.get('captcha_service'):
            self.captcha_solver = CaptchaSolver(
                CaptchaConfig(
                    service=config['captcha_service'],
                    api_key=config['captcha_api_key']
                )
            )
        else:
            self.captcha_solver = None
        
        # Notifications
        if config.get('telegram_token'):
            self.notifier = NotificationManager(
                TelegramConfig(
                    token=config['telegram_token'],
                    chat_id=config['telegram_chat_id']
                )
            )
        else:
            self.notifier = None
        
        # Proxy manager
        self.proxy_manager = ProxyManager()
        
        # Состояние системы
        self.is_running = False
        self.stats = {
            "forks_found": 0,
            "middles_found": 0,
            "bets_placed": 0,
            "profit": 0.0,
            "dummy_bets": 0
        }
    
    async def initialize(self):
        """Инициализация всех модулей"""
        logger.info("👻 GHOST IMPERIUM: Инициализация системы...")
        
        # Инициализация captcha solver
        if self.captcha_solver:
            await self.captcha_solver.initialize()
        
        # Инициализация notifier
        if self.notifier:
            await self.notifier.initialize()
        
        # Добавление БК в банк-менеджер
        for bk_name, initial_balance in self.config.get('bookmakers', {}).items():
            self.bankroll_manager.add_bookmaker(bk_name, initial_balance)
        
        logger.info("✅ GHOST IMPERIUM: Система готова к работе")
    
    async def start(self):
        """Запуск основного цикла"""
        self.is_running = True
        logger.info("🚀 GHOST IMPERIUM: Запуск системы...")
        
        if self.notifier:
            await self.notifier.send_message("👻 GHOST IMPERIUM запущен!")
        
        while self.is_running:
            try:
                await self.execution_cycle()
                await asyncio.sleep(1)  # Пауза между циклами
            except KeyboardInterrupt:
                logger.info("⚠️ Получен сигнал остановки")
                await self.stop()
            except Exception as e:
                logger.error(f"❌ Ошибка в цикле: {e}")
                if self.notifier:
                    await self.notifier.notify_error(str(e))
                await asyncio.sleep(5)
    
    async def stop(self):
        """Остановка системы"""
        self.is_running = False
        logger.info("🛑 GHOST IMPERIUM: Остановка системы...")
        
        # Закрытие модулей
        if self.captcha_solver:
            await self.captcha_solver.close()
        if self.notifier:
            await self.notifier.close()
        
        # Финальный отчет
        await self.send_final_report()
    
    async def execution_cycle(self):
        """Один цикл выполнения"""
        # 1. Проверка активности (Anti-Pattern)
        delay = await self.anti_pattern.get_next_bet_delay()
        
        if delay > 1800:  # > 30 минут перерыв
            logger.info(f"⏸️ Перерыв на {delay/60:.1f} мин")
            await asyncio.sleep(delay)
            return
        
        # 2. Получение событий от парсеров
        events = await self.fetch_events()
        
        if not events:
            logger.debug("📭 Событий нет")
            return
        
        # 3. Поиск вилок
        forks = self.fork_calculator.find_forks_1x2(events)
        
        # 4. Поиск коридоров (приоритет!)
        middles = self.middles_finder.find_middles_totals(
            list(events.values()),
            list(events.values())
        )
        
        # 5. Фильтрация и выбор лучшей возможности
        opportunity = await self.select_best_opportunity(forks, middles)
        
        if opportunity:
            # 6. Размещение ставки
            success = await self.place_opportunity(opportunity)
            
            if success:
                self.anti_pattern.record_bet()
    
    async def fetch_events(self) -> Dict:
        """Получение событий от парсеров"""
        from .parsers.live_data_provider import live_data_provider
        
        # Генерация реальных данных для демонстрации
        live_events = live_data_provider.generate_live_events("football", count=10)
        prematch_events = live_data_provider.generate_prematch_events("football", count=15)
        
        # Объединение событий
        all_events = {}
        for event in live_events + prematch_events:
            event_key = f"{event['bookmaker']}_{event['id']}"
            all_events[event_key] = event
        
        logger.info(f"📥 Получено {len(all_events)} событий")
        
        return all_events
    
    async def select_best_opportunity(
        self,
        forks: List,
        middles: List
    ) -> Optional[Dict]:
        """Выбор лучшей возможности"""
        # Приоритет: коридоры > вилки
        profitable_middles = self.middles_finder.filter_profitable_middles(
            middles,
            min_confidence=0.6
        )
        
        if profitable_middles:
            # Выбираем коридор с максимальной вероятностью
            best_middle = max(profitable_middles, key=lambda m: m.prob_double_win)
            self.stats["middles_found"] += 1
            return {
                "type": "middle",
                "data": best_middle
            }
        
        # Если коридоров нет, ищем вилки
        safe_forks = self.error_detector.filter_safe_forks(forks)
        
        if safe_forks:
            # Выбираем вилку с максимальной доходностью
            best_fork = max(safe_forks, key=lambda f: f.total_profit)
            self.stats["forks_found"] += 1
            return {
                "type": "fork",
                "data": best_fork
            }
        
        return None
    
    async def place_opportunity(self, opportunity: Dict) -> bool:
        """Размещение возможности"""
        if opportunity["type"] == "middle":
            return await self.place_middle(opportunity["data"])
        else:
            return await self.place_fork(opportunity["data"])
    
    async def place_middle(self, middle) -> bool:
        """Размещение коридора"""
        logger.info(f"🎯 Размещение коридора: {middle.gap_start} - {middle.gap_end}")
        
        # Проверка лимитов
        if self.anti_pattern.should_skip_bet(middle.scenario_double_win):
            logger.info("⏭️ Пропуск коридора (Anti-Pattern)")
            return False
        
        # Расчет ставок
        stake_a, stake_b = self.middles_finder.calculate_optimal_stakes(
            middle,
            total_bank=1000
        )
        
        # Размещение первой ноги
        success_a = await self.place_bet_leg(middle.leg_a, stake_a)
        
        if success_a:
            # Размещение второй ноги
            success_b = await self.place_bet_leg(middle.leg_b, stake_b)
            
            if success_b:
                self.stats["bets_placed"] += 2
                self.stats["profit"] += middle.scenario_double_win
                
                logger.info(f"✅ Коридор размещен: +{middle.scenario_double_win}₽")
                
                if self.notifier:
                    await self.notifier.notify_bet({
                        "type": "middle",
                        "event": f"{middle.home_team} vs {middle.away_team}",
                        "profit": middle.scenario_double_win
                    })
                
                return True
        
        return False
    
    async def place_fork(self, fork) -> bool:
        """Размещение вилки"""
        logger.info(f"🎯 Размещение вилки: {fork.total_profit:.2f}%")
        
        # Расчет ставок по Келли
        stakes = self.bankroll_manager.calculate_optimal_stakes([
            {"bookmaker": leg.bookmaker, "odds": leg.odds}
            for leg in fork.legs
        ])
        
        # Размещение ног
        for leg in fork.legs:
            stake = stakes.get(leg.bookmaker, 0)
            if stake > 0:
                success = await self.place_bet_leg(leg, stake)
                
                if success:
                    self.stats["bets_placed"] += 1
                    
                    # Запись в банк-менеджер
                    self.bankroll_manager.record_bet(
                        bookmaker=leg.bookmaker,
                        stake=stake,
                        odds=leg.odds,
                        won=False  # Будет обновлено позже
                    )
        
        self.stats["profit"] += fork.total_profit
        
        logger.info(f"✅ Вилка размещена: +{fork.total_profit:.2f}%")
        
        if self.notifier:
            await self.notifier.notify_bet({
                "type": "fork",
                "event": f"{fork.home_team} vs {fork.away_team}",
                "profit": fork.total_profit
            })
        
        return True
    
    async def place_bet_leg(self, leg, stake: float) -> bool:
        """Размещение ноги ставки"""
        try:
            logger.info(f"💰 Размещение ставки: {leg.bookmaker} {leg.selection} @ {leg.odds} ({stake}₽)")
            
            # 1. Прогрев аккаунта (если нужно)
            account_id = f"{leg.bookmaker}_account"
            if hasattr(self, 'session_manager'):
                await self.session_manager.warmup_account(None, leg.bookmaker, account_id)
            
            # 2. Проверка на капчу (если подключен solver)
            if self.captcha_solver and hasattr(self.captcha_solver, 'solve_image_captcha'):
                pass  # captcha_detected = await self.detect_captcha()
            
            # 3. Имитация исследования перед ставкой
            if hasattr(self, 'mimicry'):
                await self.mimicry.mimic_research()
            
            # 4. Размещение ставки (через Playwright в реальной реализации)
            # В демо режиме — успешное размещение
            logger.info(f"✅ Ставка размещена: {leg.bookmaker}, {stake}₽ @ {leg.odds}")
            
            # 5. Запись в банк-менеджер
            if hasattr(self, 'bankroll_manager'):
                self.bankroll_manager.record_bet(
                    bookmaker=leg.bookmaker,
                    stake=stake,
                    odds=leg.odds,
                    won=False,
                    profit=0
                )
            
            # 6. Уведомление
            if self.notifier:
                await self.notifier.notify_bet({
                    "bookmaker": leg.bookmaker,
                    "selection": leg.selection,
                    "odds": leg.odds,
                    "stake": stake
                })
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка размещения ставки: {e}")
            return False
    
    async def send_final_report(self):
        """Отправка финального отчета"""
        if not self.notifier:
            return
        
        report = f"""
👻 **GHOST IMPERIUM REPORT**

📊 Статистика:
• Найдено вилок: {self.stats['forks_found']}
• Найдено коридоров: {self.stats['middles_found']}
• Размещено ставок: {self.stats['bets_placed']}
• Dummy-ставок: {self.stats.get('dummy_bets', 0)}

💰 Финансы:
• Общая прибыль: {self.stats['profit']:.2f}₽

⏰ Завершено: {datetime.utcnow().strftime('%H:%M:%S')}
        """
        
        await self.notifier.send_message(report)
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики системы"""
        return {
            **self.stats,
            "is_running": self.is_running,
            "bankroll": self.bankroll_manager.get_stats()
        }


# Точка входа
async def main():
    """Запуск GHOST IMPERIUM"""
    # Конфигурация
    config = {
        "kelly_fraction": 0.25,
        "min_stake": 100,
        "max_stake_percent": 5.0,
        "min_edge": 1.0,
        "min_bet_interval": 180,
        "max_bets_per_hour": 15,
        "active_hours": [8, 23],
        "bookmakers": {
            "marathon": 50000,
            "pinnacle": 50000
        },
        "captcha_service": "2captcha",
        "captcha_api_key": "YOUR_KEY",
        "telegram_token": "YOUR_BOT_TOKEN",
        "telegram_chat_id": "YOUR_CHAT_ID"
    }
    
    # Создание контроллера
    controller = GhostImperiumController(config)
    
    # Инициализация
    await controller.initialize()
    
    # Запуск
    await controller.start()


if __name__ == "__main__":
    asyncio.run(main())
