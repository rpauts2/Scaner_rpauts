"""
Telegram Web App Module
Полноценный интерфейс управления в Telegram
"""
import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from loguru import logger
import json

try:
    from aiogram import Bot, Dispatcher, types
    from aiogram.filters import Command
    from aiogram.types import (
        InlineKeyboardMarkup,
        InlineKeyboardButton,
        WebAppInfo,
        FSInputFile
    )
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    AIOMGRAM_AVAILABLE = True
except ImportError:
    AIOMGRAM_AVAILABLE = False
    logger.warning("aiogram не установлен. Telegram Web App недоступен.")


class TelegramWebApp:
    """
    Telegram Web App для управления системой
    """
    
    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id
        self.bot: Optional[Bot] = None
        self.dp: Optional[Dispatcher] = None
        self.controller = None  # Ссылка на главный контроллер
        
        if AIOMGRAM_AVAILABLE:
            self.bot = Bot(token=token)
            self.dp = Dispatcher()
            self._setup_handlers()
    
    def _setup_handlers(self):
        """Настройка обработчиков команд"""
        
        @self.dp.message(Command("start"))
        async def cmd_start(message: types.Message):
            """Команда /start"""
            keyboard = InlineKeyboardBuilder()
            
            keyboard.button(
                text="🚀 Запустить систему",
                webapp=WebAppInfo(url="https://your-domain.com/webapp")
            )
            keyboard.button(text="📊 Статистика", callback_data="stats")
            keyboard.button(text="⚙️ Настройки", callback_data="settings")
            
            await message.answer(
                "👻 **GHOST IMPERIUM**\n\n"
                "Управление системой арбитража",
                reply_markup=keyboard.as_markup(),
                parse_mode="Markdown"
            )
        
        @self.dp.message(Command("status"))
        async def cmd_status(message: types.Message):
            """Команда /status"""
            if not self.controller:
                await message.answer("❌ Контроллер не подключен")
                return
            
            stats = self.controller.get_stats()
            
            # Формирование отчета
            report = self._format_status_report(stats)
            
            # Создание графика (если есть данные)
            chart_file = await self._create_profit_chart(stats)
            
            if chart_file:
                await message.answer_photo(
                    photo=FSInputFile(chart_file),
                    caption=report,
                    parse_mode="Markdown"
                )
            else:
                await message.answer(report, parse_mode="Markdown")
        
        @self.dp.message(Command("stop"))
        async def cmd_stop(message: types.Message):
            """Команда /stop"""
            if self.controller:
                await self.controller.stop()
                await message.answer("🛑 Система остановлена")
            else:
                await message.answer("❌ Контроллер не подключен")
        
        @self.dp.callback_query(lambda c: c.data == "stats")
        async def callback_stats(callback: types.CallbackQuery):
            """Обработчик кнопки статистики"""
            if not self.controller:
                return
            
            stats = self.controller.get_stats()
            report = self._format_status_report(stats)
            
            await callback.message.answer(report, parse_mode="Markdown")
        
        @self.dp.callback_query(lambda c: c.data == "settings")
        async def callback_settings(callback: types.CallbackQuery):
            """Обработчик кнопки настроек"""
            keyboard = InlineKeyboardBuilder()
            
            keyboard.button(text="⚙️ Режим работы", callback_data="set_mode")
            keyboard.button(text="💰 Лимиты", callback_data="set_limits")
            keyboard.button(text="🔔 Уведомления", callback_data="set_notify")
            keyboard.button(text="« Назад", callback_data="back")
            
            await callback.message.answer(
                "⚙️ **Настройки**",
                reply_markup=keyboard.as_markup(),
                parse_mode="Markdown"
            )
    
    def _format_status_report(self, stats: Dict[str, Any]) -> str:
        """Форматирование отчета о статусе"""
        is_running = stats.get('is_running', False)
        status_emoji = "🟢" if is_running else "🔴"
        
        bankroll = stats.get('bankroll', {})
        total_profit = bankroll.get('total_profit', 0)
        roi = bankroll.get('overall_roi', 0)
        
        report = f"""
{status_emoji} **GHOST IMPERIUM STATUS**

📊 **Общее:**
• Статус: {'🟢 ONLINE' if is_running else '🔴 OFFLINE'}
• Аккаунтов: {bankroll.get('total_accounts', 0)}
• Банк: {bankroll.get('total_bankroll', 0):,.0f} ₽

💰 **Финансы:**
• Прибыль: {total_profit:,.0f} ₽
• ROI: {roi:.2f}%
• Ставок: {bankroll.get('total_bets', 0)}

🎯 **Сегодня:**
• Вилок: {stats.get('forks_found', 0)}
• Коридоров: {stats.get('middles_found', 0)}
• Размещено: {stats.get('bets_placed', 0)}

⏰ {datetime.utcnow().strftime('%H:%M:%S')}
        """.strip()
        
        return report
    
    async def _create_profit_chart(self, stats: Dict[str, Any]) -> Optional[str]:
        """Создание графика профита"""
        try:
            import matplotlib.pyplot as plt
            import matplotlib
            matplotlib.use('Agg')
            
            # Получение данных из БД
            from backend.storage.database import db
            daily_data = db.get_daily_profit(days=7)
            
            if not daily_data:
                return None
            
            # Создание графика
            dates = [row['date'] for row in reversed(daily_data)]
            profits = [row['profit'] for row in reversed(daily_data)]
            
            plt.figure(figsize=(10, 6))
            plt.bar(dates, profits, color='#00CC96' if all(p >= 0 for p in profits) else '#EF553B')
            plt.title('Ежедневный профит (7 дней)', fontsize=14)
            plt.xlabel('Дата')
            plt.ylabel('Профит (₽)')
            plt.xticks(rotation=45)
            plt.grid(axis='y', alpha=0.3)
            plt.tight_layout()
            
            chart_path = "data/profit_chart.png"
            plt.savefig(chart_path)
            plt.close()
            
            return chart_path
            
        except Exception as e:
            logger.error(f"Ошибка создания графика: {e}")
            return None
    
    async def send_fork_alert(self, fork_data: Dict[str, Any]):
        """Отправка алерта о вилке"""
        if not self.bot:
            return
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="✅ Подтвердить", callback_data=f"fork_confirm:{fork_data['id']}")
        keyboard.button(text="❌ Пропустить", callback_data=f"fork_skip:{fork_data['id']}")
        
        message = f"""
🎯 **НОВАЯ ВИЛКА**

📊 {fork_data.get('sport', 'Футбол')} • {fork_data.get('league', '')}
🏟️ {fork_data.get('home_team')} vs {fork_data.get('away_team')}

📈 **Доходность:** {fork_data.get('total_profit', 0):.2f}%
🎯 **Рынок:** {fork_data.get('market_type', '1X2')}
⚡ **Уверенность:** {fork_data.get('confidence', 0):.0%}

**Ноги:**
"""
        
        for leg in fork_data.get('legs', []):
            message += f"• {leg['bookmaker']}: {leg['selection']} @ {leg['odds']:.2f}\n"
        
        await self.bot.send_message(
            self.chat_id,
            message,
            reply_markup=keyboard.as_markup(),
            parse_mode="Markdown"
        )
    
    async def send_chain_alert(self, chain_data: Dict[str, Any], step: int):
        """Отправка алерта о шаге экспресса"""
        if not self.bot:
            return
        
        keyboard = InlineKeyboardBuilder()
        keyboard.button(text="✅ Хеджировать", callback_data=f"chain_hedge:{chain_data['id']}:{step}")
        keyboard.button(text="⏭️ Пропустить", callback_data=f"chain_skip:{chain_data['id']}:{step}")
        
        event = chain_data['events'][step]
        
        message = f"""
🚂 **EXPRESS PRO: ШАГ {step + 1}/{len(chain_data['events'])}**

📊 {event['home_team']} vs {event['away_team']}
⏰ {event['start_time']}

🛡️ **ХЕДЖ:**
Ставка: {event.get('hedge_stake', 0):.0f}₽
Кэф: {event.get('hedge_odds', 0):.2f}
Гарантия: +{event.get('guaranteed_profit', 0):.0f}₽
        """
        
        await self.bot.send_message(
            self.chat_id,
            message,
            reply_markup=keyboard.as_markup(),
            parse_mode="Markdown"
        )
    
    async def send_limit_alert(self, account_id: str, bookmaker: str, old_limit: float, new_limit: float):
        """Отправка алерта об изменении лимита"""
        if not self.bot:
            return
        
        change = ((new_limit - old_limit) / old_limit * 100) if old_limit > 0 else 0
        emoji = "🔴" if change < -50 else "⚠️" if change < 0 else "🟢"
        
        message = f"""
{emoji} **ИЗМЕНЕНИЕ ЛИМИТА**

👤 Аккаунт: {account_id}
📊 БК: {bookmaker}

💰 Старый: {old_limit:,.0f}₽
💰 Новый: {new_limit:,.0f}₽
📉 Изменение: {change:.1f}%
        """
        
        keyboard = InlineKeyboardBuilder()
        if change < -50:
            keyboard.button(text="💸 Вывести средства", callback_data=f"withdraw:{account_id}:{bookmaker}")
        
        await self.bot.send_message(
            self.chat_id,
            message,
            reply_markup=keyboard.as_markup(),
            parse_mode="Markdown"
        )
    
    async def start_polling(self):
        """Запуск опроса Telegram"""
        if not self.dp:
            logger.error("Telegram Web App не инициализирован")
            return
        
        logger.info("📱 Telegram Web App запущен")
        await self.dp.start_polling(self.bot)
    
    async def stop(self):
        """Остановка бота"""
        if self.bot:
            await self.bot.session.close()
            await self.bot.close()
    
    def set_controller(self, controller):
        """Установка ссылки на контроллер"""
        self.controller = controller


# Глобальный объект
web_app: Optional[TelegramWebApp] = None
