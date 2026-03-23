"""
Redis Client Module
Хранение данных в Redis с правильными путями
"""
import json
import os
from typing import Optional, List, Dict, Any
from datetime import datetime
from loguru import logger
import redis

# Абсолютный путь к директории проекта
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class RedisClient:
    """Клиент для работы с Redis"""
    
    def __init__(self, host: str = "localhost", port: int = 6379, db: int = 0, password: str = None):
        # Используем абсолютный путь для логов
        log_path = os.path.join(PROJECT_ROOT, 'data', 'logs')
        os.makedirs(log_path, exist_ok=True)
        
        try:
            self.client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=True
            )
            self._test_connection()
            logger.info(f"✅ Redis подключен: {host}:{port}")
        except redis.ConnectionError as e:
            logger.error(f"❌ Не удалось подключиться к Redis: {e}")
            logger.warning("⚠️ Работа без Redis ограничена")
            self.client = None
    
    def _test_connection(self):
        """Проверка подключения"""
        try:
            self.client.ping()
        except redis.ConnectionError as e:
            raise e
    
    def _event_key(self, bookmaker: str, event_id: str) -> str:
        """Ключ для события"""
        return f"event:{bookmaker}:{event_id}"
    
    def _odds_key(self, bookmaker: str, event_id: str) -> str:
        """Ключ для коэффициентов"""
        return f"odds:{bookmaker}:{event_id}"
    
    def _index_key(self, sport: str, is_live: bool) -> str:
        """Ключ для индекса событий"""
        live_str = "live" if is_live else "prematch"
        return f"index:{sport}:{live_str}"
    
    def save_event(self, event: Dict[str, Any], ttl: int = 300):
        """
        Сохранение события в Redis
        
        Args:
            event: Событие для сохранения
            ttl: Время жизни в секундах
        """
        if not self.client:
            logger.warning("⚠️ Redis не подключен, событие не сохранено")
            return
        
        try:
            bookmaker = event.get("bookmaker", "unknown")
            event_id = event.get("id", "unknown")
            
            event_key = self._event_key(bookmaker, event_id)
            odds_key = self._odds_key(bookmaker, event_id)
            
            # Сохраняем метаданные события
            event_data = {
                "id": event_id,
                "sport": event.get("sport", ""),
                "league": event.get("league", ""),
                "home_team": event.get("home_team", ""),
                "away_team": event.get("away_team", ""),
                "start_time": event.get("start_time", ""),
                "is_live": event.get("is_live", False),
                "bookmaker": bookmaker,
                "odds_key": odds_key
            }
            
            pipe = self.client.pipeline()
            pipe.setex(event_key, ttl, json.dumps(event_data, ensure_ascii=False))
            
            # Сохраняем коэффициенты отдельно
            if event.get("odds"):
                odds_data = [
                    {
                        "market": odd.get("market", ""),
                        "selection": odd.get("selection", ""),
                        "value": odd.get("value", 0),
                        "handicap": odd.get("handicap"),
                        "timestamp": odd.get("timestamp", datetime.utcnow().isoformat())
                    }
                    for odd in event["odds"]
                ]
                pipe.setex(odds_key, ttl, json.dumps(odds_data, ensure_ascii=False))
            
            # Добавляем в индекс
            index_key = self._index_key(event.get("sport", "football"), event.get("is_live", False))
            pipe.sadd(index_key, event_key)
            pipe.expire(index_key, ttl)
            
            pipe.execute()
            
        except Exception as e:
            logger.error(f"❌ Ошибка сохранения события в Redis: {e}")
    
    def get_event(self, bookmaker: str, event_id: str) -> Optional[Dict[str, Any]]:
        """Получение события"""
        if not self.client:
            return None
        
        try:
            event_key = self._event_key(bookmaker, event_id)
            data = self.client.get(event_key)
            if data:
                return json.loads(data)
        except Exception as e:
            logger.error(f"❌ Ошибка получения события из Redis: {e}")
        return None
    
    def get_odds(self, bookmaker: str, event_id: str) -> Optional[List[Dict[str, Any]]]:
        """Получение коэффициентов"""
        if not self.client:
            return None
        
        try:
            odds_key = self._odds_key(bookmaker, event_id)
            data = self.client.get(odds_key)
            if data:
                return json.loads(data)
        except Exception as e:
            logger.error(f"❌ Ошибка получения коэффициентов из Redis: {e}")
        return None
    
    def get_all_events(self, sport: str = "football", is_live: bool = True) -> List[Dict[str, Any]]:
        """Получение всех событий по фильтру"""
        if not self.client:
            return []
        
        try:
            index_key = self._index_key(sport, is_live)
            event_keys = self.client.smembers(index_key)
            
            events = []
            for key in event_keys:
                data = self.client.get(key)
                if data:
                    events.append(json.loads(data))
            
            return events
            
        except Exception as e:
            logger.error(f"❌ Ошибка получения списка событий из Redis: {e}")
            return []
    
    def update_odds(self, bookmaker: str, event_id: str, new_odds: List[Dict[str, Any]]):
        """Обновление коэффициентов события"""
        if not self.client:
            return
        
        try:
            odds_key = self._odds_key(bookmaker, event_id)
            event_key = self._event_key(bookmaker, event_id)
            
            # Обновляем коэффициенты
            odds_data = [
                {
                    "market": odd.get("market", ""),
                    "selection": odd.get("selection", ""),
                    "value": odd.get("value", 0),
                    "handicap": odd.get("handicap"),
                    "timestamp": datetime.utcnow().isoformat()
                }
                for odd in new_odds
            ]
            
            pipe = self.client.pipeline()
            pipe.setex(odds_key, 300, json.dumps(odds_data, ensure_ascii=False))
            
            # Обновляем timestamp события
            event_data = self.get_event(bookmaker, event_id)
            if event_data:
                event_data["updated_at"] = datetime.utcnow().isoformat()
                pipe.setex(event_key, 300, json.dumps(event_data, ensure_ascii=False))
            
            pipe.execute()
            
        except Exception as e:
            logger.error(f"❌ Ошибка обновления коэффициентов: {e}")
    
    def delete_event(self, bookmaker: str, event_id: str):
        """Удаление события"""
        if not self.client:
            return
        
        try:
            event_key = self._event_key(bookmaker, event_id)
            odds_key = self._odds_key(bookmaker, event_id)
            
            pipe = self.client.pipeline()
            pipe.delete(event_key)
            pipe.delete(odds_key)
            pipe.execute()
            
        except Exception as e:
            logger.error(f"❌ Ошибка удаления события: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики"""
        if not self.client:
            return {}
        
        try:
            keys = self.client.keys("*")
            memory_info = self.client.info("memory")
            clients_info = self.client.info("clients")
            
            return {
                "total_keys": len(keys),
                "memory_used": memory_info.get("used_memory_human", "N/A"),
                "connected_clients": clients_info.get("connected_clients", 0)
            }
        except Exception as e:
            logger.error(f"❌ Ошибка получения статистики: {e}")
            return {}
    
    def clear_all(self):
        """Очистка всех данных (для тестов)"""
        if not self.client:
            return
        
        try:
            self.client.flushdb()
            logger.info("✅ Redis очищен")
        except Exception as e:
            logger.error(f"❌ Ошибка очистки Redis: {e}")
    
    def is_connected(self) -> bool:
        """Проверка подключения"""
        if not self.client:
            return False
        
        try:
            return self.client.ping()
        except Exception:
            return False


# Глобальный клиент
redis_client: Optional[RedisClient] = None


def get_redis_client() -> Optional[RedisClient]:
    """Получение Redis клиента"""
    global redis_client
    
    if redis_client is None:
        # Загрузка из конфига
        from backend.config_loader import config
        
        redis_client = RedisClient(
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            password=config.REDIS_PASSWORD
        )
    
    return redis_client
