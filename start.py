"""
GHOST IMPERIUM v1.0
Professional Arbitrage Betting System
Main Launcher
"""
import asyncio
import sys
import os
from datetime import datetime
from loguru import logger
import yaml

# Добавляем путь к модулям
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Импорт модулей
try:
    from backend.config import load_config
    from backend.main_controller import GhostImperiumController
    from backend.storage.database import db
    from backend.antifraud import anti_ban_protection, limit_detector
    from backend.bankroll import bankroll_optimizer, bankroll_manager
    from backend.bonus import bonus_hunt_3_manager, conditions_db
    from backend.notifications import TelegramWebApp
except ImportError as e:
    print(f"❌ Ошибка импорта модулей: {e}")
    print("Убедитесь что все зависимости установлены: pip install -r requirements.txt")
    sys.exit(1)


class GhostImperiumApp:
    """
    Главное приложение GHOST IMPERIUM
    """
    
    def __init__(self):
        self.config = None
        self.controller = None
        self.telegram_app = None
        self.running = False
        
        # Настройка логгера
        self._setup_logger()
        
        logger.info("👻 GHOST IMPERIUM v1.0 Professional")
        logger.info("=" * 50)
    
    def _setup_logger(self):
        """Настройка логгера"""
        logger.remove()
        
        # Консоль
        logger.add(
            sys.stdout,
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level="INFO"
        )
        
        # Файл логов
        os.makedirs("data/logs", exist_ok=True)
        logger.add(
            "data/logs/system_{time:YYYY-MM-DD}.log",
            rotation="00:00",
            retention="30 days",
            level="DEBUG"
        )
    
    def load_config(self):
        """Загрузка конфигурации"""
        try:
            # Проверка наличия конфига
            if not os.path.exists("config/settings.yaml"):
                logger.warning("⚠️ Файл конфигурации не найден!")
                logger.info("Запуск мастера настройки...")
                self._run_setup_wizard()
            
            # Загрузка
            with open("config/settings.yaml", "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
            
            logger.info("✅ Конфигурация загружена")
            
        except Exception as e:
            logger.error(f"❌ Ошибка загрузки конфигурации: {e}")
            logger.info("Запуск мастера настройки...")
            self._run_setup_wizard()
    
    def _run_setup_wizard(self):
        """Мастер начальной настройки"""
        print("\n" + "="*50)
        print("🔧 МАСТЕР НАСТРОЙКИ GHOST IMPERIUM")
        print("="*50 + "\n")
        
        # Создаем директорию конфига
        os.makedirs("config", exist_ok=True)
        os.makedirs("config/profiles", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        os.makedirs("data/logs", exist_ok=True)
        os.makedirs("data/sessions", exist_ok=True)
        
        # Базовые настройки
        config = {
            "system": {
                "name": "GHOST IMPERIUM",
                "version": "1.0.0",
                "mode": "auto"
            },
            "auto_pilot": {
                "enabled": True,
                "max_stake": 5000,
                "max_daily_bets": 50
            },
            "protection": {
                "active_hours": [8, 23],
                "min_break_minutes": 30,
                "randomize_stakes": True
            },
            "notifications": {
                "telegram": {
                    "enabled": False,
                    "token": "",
                    "chat_id": ""
                },
                "critical_only": False
            },
            "bookmakers": {
                "pinnacle": {"enabled": True, "priority": 1},
                "marathon": {"enabled": True, "priority": 2},
                "fonbet": {"enabled": True, "priority": 2},
                "olimp": {"enabled": True, "priority": 3},
                "1xbet": {"enabled": True, "priority": 3},
                "betwinner": {"enabled": True, "priority": 3}
            },
            "bankroll": {
                "total_budget": 100000,
                "kelly_fraction": 0.25,
                "min_stake": 100,
                "max_stake_percent": 5.0
            }
        }
        
        # Вопросы пользователю
        print("💰 Какой у вас общий бюджет для отыгрыша?")
        try:
            budget = int(input("> "))
            config["bankroll"]["total_budget"] = budget
        except:
            logger.warning("Некорректный ввод, используем значение по умолчанию")
        
        print("\n📱 Включить Telegram уведомления? (y/n)")
        if input("> ").lower() == "y":
            print("Введите Telegram токен бота:")
            config["notifications"]["telegram"]["token"] = input("> ")
            print("Введите Chat ID:")
            config["notifications"]["telegram"]["chat_id"] = input("> ")
            config["notifications"]["telegram"]["enabled"] = True
        
        print("\n🎯 Выберите режим работы:")
        print("1. Full Auto-Pilot (авто-размещение до 5000₽)")
        print("2. Semi-Auto (подтверждение всех ставок)")
        print("3. Manual (только поиск вилок)")
        
        mode = input("> ").strip()
        if mode == "1":
            config["system"]["mode"] = "auto"
        elif mode == "2":
            config["system"]["mode"] = "semi"
        else:
            config["system"]["mode"] = "manual"
        
        # Сохранение
        with open("config/settings.yaml", "w", encoding="utf-8") as f:
            yaml.dump(config, f, allow_unicode=True, default_flow_style=False)
        
        logger.info("✅ Конфигурация сохранена в config/settings.yaml")
        self.config = config
    
    async def initialize(self):
        """Инициализация системы"""
        logger.info("🔄 Инициализация системы...")
        
        try:
            # Инициализация базы данных
            db  # Авто-создание таблиц
            
            # Инициализация контроллера
            self.controller = GhostImperiumController(self.config)
            await self.controller.initialize()
            
            # Инициализация Telegram
            if self.config["notifications"]["telegram"]["enabled"]:
                self.telegram_app = TelegramWebApp(
                    self.config["notifications"]["telegram"]["token"],
                    self.config["notifications"]["telegram"]["chat_id"]
                )
                self.telegram_app.set_controller(self.controller)
                asyncio.create_task(self.telegram_app.start_polling())
                logger.info("✅ Telegram бот запущен")
            
            # Регистрация аккаунтов в системе защиты
            for acc_id, bk_name in self.controller.accounts.items():
                anti_ban_protection.register_account(acc_id, bk_name, datetime.utcnow())
                limit_detector.register_account(acc_id, bk_name, 100000)
            
            logger.info("✅ Система инициализирована")
            
        except Exception as e:
            logger.error(f"❌ Ошибка инициализации: {e}")
            raise
    
    async def run(self):
        """Запуск основного цикла"""
        self.running = True
        
        logger.info("🚀 Запуск системы...")
        logger.info(f"Режим: {self.config['system']['mode']}")
        
        if self.telegram_app:
            await self.telegram_app.send_message(
                "👻 GHOST IMPERIUM запущен!\n\n"
                f"Режим: {self.config['system']['mode']}\n"
                f"Бюджет: {self.config['bankroll']['total_budget']}₽\n\n"
                "Система готова к работе!"
            )
        
        try:
            # Запуск основного цикла контроллера
            await self.controller.run()
            
        except KeyboardInterrupt:
            logger.info("⚠️ Получен сигнал остановки")
            await self.stop()
        except Exception as e:
            logger.error(f"❌ Критическая ошибка: {e}")
            await self.stop()
            raise
    
    async def stop(self):
        """Остановка системы"""
        logger.info("🛑 Остановка системы...")
        
        self.running = False
        
        if self.controller:
            await self.controller.stop()
        
        if self.telegram_app:
            await self.telegram_app.stop()
        
        # Финальный отчет
        if self.controller:
            stats = self.controller.get_stats()
            logger.info("📊 ФИНАЛЬНАЯ СТАТИСТИКА:")
            logger.info(f"  Вилок найдено: {stats.get('forks_found', 0)}")
            logger.info(f"  Ставок размещено: {stats.get('bets_placed', 0)}")
            logger.info(f"  Прибыль: {stats.get('profit', 0):.2f}₽")
        
        logger.info("✅ Система остановлена")


def main():
    """Точка входа"""
    print("\n" + "="*50)
    print("👻 GHOST IMPERIUM v1.0 Professional")
    print("="*50 + "\n")
    
    # Создание приложения
    app = GhostImperiumApp()
    
    # Загрузка конфигурации
    app.load_config()
    
    # Запуск
    try:
        asyncio.run(app.initialize())
        asyncio.run(app.run())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        logger.error(f"💀 Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
