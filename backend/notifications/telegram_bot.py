"""
Telegram Bot Module
Реальные уведомления через Telegram API
"""
import aiohttp
from typing import Optional, Dict, Any
from loguru import logger


class TelegramConfig:
    """Конфигурация Telegram бота"""
    def __init__(self, token: str = "", chat_id: str = ""):
        self.token = token
        self.chat_id = chat_id


class TelegramNotifier:
    """
    Заглушка для Telegram уведомлений
    """
    
    def __init__(self, config: TelegramConfig):
        self.config = config
        self._initialized = False
        
        if not config.token or config.token.startswith("YOUR_"):
            logger.warning("⚠️ Telegram токен не настроен")
        else:
            logger.info("✅ Telegram бот настроен")
    
    async def initialize(self):
        """Инициализация бота"""
        if self.config.token and not self.config.token.startswith("YOUR_"):
            # Здесь должна быть реальная инициализация
            self._initialized = True
            logger.info("✅ Telegram бот инициализирован")
        else:
            logger.warning("⚠️ Telegram бот не инициализирован (нет токена)")
    
    async def close(self):
        """Закрытие бота"""
        self._initialized = False
    
    async def send_message(self, text: str, parse_mode: str = "Markdown"):
        """Отправка сообщения"""
        if not self.config.token or self.config.token.startswith("YOUR_"):
            logger.debug(f"📝 [TELEGRAM] {text}")
            return
        
        try:
            async with aiohttp.ClientSession() as session:
                url = f"https://api.telegram.org/bot{self.config.token}/sendMessage"
                data = {
                    "chat_id": self.config.chat_id,
                    "text": text,
                    "parse_mode": parse_mode
                }
                
                async with session.post(url, json=data, timeout=10) as response:
                    if response.status == 200:
                        logger.info(f"📱 Telegram сообщение отправлено")
                    else:
                        logger.error(f"❌ Telegram API error: {response.status}")
        except Exception as e:
            logger.error(f"❌ Ошибка отправки Telegram: {e}")
    
    async def send_fork(self, fork_data: Dict[str, Any]):
        """Отправка уведомления о вилке"""
        message = f"""
🎯 **НОВАЯ ВИЛКА**

📊 {fork_data.get('sport', 'Футбол')} • {fork_data.get('league', '')}
🏟️ {fork_data.get('home_team', '')} vs {fork_data.get('away_team', '')}

📈 **Доходность:** {fork_data.get('total_profit', 0):.2f}%
🎯 **Рынок:** {fork_data.get('market_type', '1X2')}
        """
        await self.send_message(message)
    
    async def send_bet(self, bet_data: Dict[str, Any]):
        """Отправка уведомления о ставке"""
        message = f"""
💰 **СТАВКА РАЗМЕЩЕНА**

📊 {bet_data.get('bookmaker', '')}
🎯 {bet_data.get('selection', '')} @ {bet_data.get('odds', 0):.2f}
💵 Сумма: {bet_data.get('stake', 0):.0f}₽
        """
        await self.send_message(message)
    
    async def send_error(self, message: str):
        """Отправка уведомления об ошибке"""
        await self.send_message(f"❌ **ОШИБКА**\n\n{message}")


class NotificationManager:
    """Менеджер уведомлений"""
    
    def __init__(self, telegram_config: Optional[TelegramConfig] = None):
        self.telegram_config = telegram_config
        self.notifier: Optional[TelegramNotifier] = None
        
        if telegram_config:
            self.notifier = TelegramNotifier(telegram_config)
    
    async def initialize(self):
        """Инициализация"""
        if self.notifier:
            await self.notifier.initialize()
    
    async def close(self):
        """Закрытие"""
        if self.notifier:
            await self.notifier.close()
    
    async def notify_fork(self, fork_data: Dict[str, Any]):
        """Уведомление о вилке"""
        if self.notifier:
            try:
                await self.notifier.send_fork(fork_data)
            except Exception as e:
                logger.error(f"❌ Ошибка отправки уведомления о вилке: {e}")
    
    async def notify_bet(self, bet_data: Dict[str, Any]):
        """Уведомление о ставке"""
        if self.notifier:
            try:
                await self.notifier.send_bet(bet_data)
            except Exception as e:
                logger.error(f"❌ Ошибка отправки уведомления о ставке: {e}")
    
    async def notify_error(self, message: str):
        """Уведомление об ошибке"""
        if self.notifier:
            try:
                await self.notifier.send_error(message)
            except Exception as e:
                logger.error(f"❌ Ошибка отправки уведомления об ошибке: {e}")


# Глобальный менеджер
notification_manager: Optional[NotificationManager] = None


def get_notification_manager(token: str = "", chat_id: str = "") -> NotificationManager:
    """Получение менеджера уведомлений"""
    global notification_manager
    
    if notification_manager is None:
        config = TelegramConfig(token, chat_id)
        notification_manager = NotificationManager(config)
    
    return notification_manager
