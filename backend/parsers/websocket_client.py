"""
WebSocket Client Module
Мгновенное получение коэффициентов через WebSocket
"""
import asyncio
import json
from typing import Optional, Dict, Any, Callable, List
from datetime import datetime
from loguru import logger

try:
    import websockets
    WEBSOCKETS_AVAILABLE = True
except ImportError:
    WEBSOCKETS_AVAILABLE = False
    logger.warning("websockets не установлен. WebSocket клиент недоступен.")


class PinnacleWebSocket:
    """
    WebSocket клиент для Pinnacle API
    Мгновенное получение изменений коэффициентов
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.is_running = False
        self.callbacks: List[Callable] = []
        self.last_update = datetime.utcnow()
        
        # URL для WebSocket (нужно актуализировать)
        self.ws_url = "wss://api.pinnacle.com/v2/ws"
        
        # Статистика
        self.messages_received = 0
        self.errors = 0
    
    async def connect(self):
        """Подключение к WebSocket"""
        if not WEBSOCKETS_AVAILABLE:
            logger.error("websockets не установлен")
            return
        
        try:
            self.ws = await websockets.connect(
                self.ws_url,
                extra_headers={
                    "Authorization": f"Basic {self.api_key}",
                    "Accept": "application/json"
                },
                ping_interval=30,
                ping_timeout=10
            )
            
            self.is_running = True
            logger.info("✅ WebSocket подключен к Pinnacle")
            
            # Подписка на обновления
            await self._subscribe()
            
        except Exception as e:
            logger.error(f"❌ Ошибка подключения WebSocket: {e}")
            self.errors += 1
    
    async def _subscribe(self):
        """Подписка на обновления коэффициентов"""
        subscription = {
            "action": "subscribe",
            "channels": [
                "live_odds",
                "prematch_odds",
                "line_updates"
            ]
        }
        
        await self.ws.send(json.dumps(subscription))
        logger.debug("📡 Подписка на обновления отправлена")
    
    async def listen(self):
        """Слушание WebSocket"""
        if not self.ws or not self.is_running:
            return
        
        try:
            async for message in self.ws:
                self.messages_received += 1
                self.last_update = datetime.utcnow()
                
                # Парсинг сообщения
                data = json.loads(message)
                
                # Обработка callback'ами
                for callback in self.callbacks:
                    await callback(data)
        
        except websockets.ConnectionClosed:
            logger.warning("⚠️ WebSocket соединение закрыто")
            self.is_running = False
        except Exception as e:
            logger.error(f"❌ Ошибка при слушании WebSocket: {e}")
            self.errors += 1
    
    async def send_message(self, message: Dict[str, Any]):
        """Отправка сообщения"""
        if self.ws and self.is_running:
            await self.ws.send(json.dumps(message))
    
    def on_update(self, callback: Callable):
        """Регистрация callback'а на обновления"""
        self.callbacks.append(callback)
    
    async def disconnect(self):
        """Отключение от WebSocket"""
        self.is_running = False
        
        if self.ws:
            await self.ws.close()
            logger.info("🔌 WebSocket отключен")
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика подключения"""
        return {
            "connected": self.is_running,
            "messages_received": self.messages_received,
            "errors": self.errors,
            "last_update": self.last_update.isoformat()
        }


class OddsStreamProcessor:
    """
    Процессор потока коэффициентов
    Фильтрация и агрегация обновлений
    """
    
    def __init__(self):
        self.odds_cache: Dict[str, Dict[str, Any]] = {}
        self.update_callbacks: List[Callable] = []
        self.significant_change_threshold = 0.05  # 5% изменение
    
    async def process_update(self, data: Dict[str, Any]):
        """Обработка обновления коэффициентов"""
        event_id = data.get('event_id')
        market = data.get('market')
        odds = data.get('odds')
        
        if not event_id or not odds:
            return
        
        # Проверка на значительное изменение
        if event_id in self.odds_cache:
            old_odds = self.odds_cache[event_id].get(market, {})
            
            for selection, new_value in odds.items():
                old_value = old_odds.get(selection, new_value)
                
                if old_value > 0:
                    change = abs(new_value - old_value) / old_value
                    
                    if change >= self.significant_change_threshold:
                        logger.info(
                            f"🚨 ЗНАЧИМОЕ ИЗМЕНЕНИЕ: "
                            f"{event_id} {market} {selection}: "
                            f"{old_value:.2f} → {new_value:.2f} ({change:.1%})"
                        )
                        
                        # Уведомление callback'ов
                        for callback in self.update_callbacks:
                            await callback({
                                "event_id": event_id,
                                "market": market,
                                "selection": selection,
                                "old_odds": old_value,
                                "new_odds": new_value,
                                "change_percent": change
                            })
        
        # Обновление кэша
        if event_id not in self.odds_cache:
            self.odds_cache[event_id] = {}
        
        self.odds_cache[event_id][market] = odds
    
    def on_significant_change(self, callback: Callable):
        """Регистрация callback'а на значимые изменения"""
        self.update_callbacks.append(callback)


class WebSocketManager:
    """
    Менеджер WebSocket подключений
    Управление несколькими подключениями (Pinnacle, Betfair, etc.)
    """
    
    def __init__(self):
        self.connections: Dict[str, any] = {}
        self.processor = OddsStreamProcessor()
        self.is_running = False
    
    async def add_connection(self, name: str, ws_client: any):
        """Добавление WebSocket подключения"""
        self.connections[name] = ws_client
        
        # Регистрация процессора
        ws_client.on_update(self.processor.process_update)
        
        logger.info(f"🔗 Добавлено WebSocket подключение: {name}")
    
    async def start(self):
        """Запуск всех подключений"""
        self.is_running = True
        
        tasks = []
        for name, ws in self.connections.items():
            await ws.connect()
            tasks.append(asyncio.create_task(ws.listen()))
        
        logger.info(f"🚀 Запущено {len(tasks)} WebSocket подключений")
        
        # Ожидание всех подключений
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def stop(self):
        """Остановка всех подключений"""
        self.is_running = False
        
        for name, ws in self.connections.items():
            await ws.disconnect()
        
        logger.info("🛑 Все WebSocket подключения остановлены")
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика всех подключений"""
        return {
            "connections": {
                name: ws.get_stats()
                for name, ws in self.connections.items()
            },
            "processor_stats": {
                "cached_events": len(self.processor.odds_cache),
                "callbacks": len(self.processor.update_callbacks)
            }
        }


# Глобальный менеджер
ws_manager = WebSocketManager()
