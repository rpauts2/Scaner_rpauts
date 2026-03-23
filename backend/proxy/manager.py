"""
Proxy Manager Module
Управление прокси, ротация, Geo-Match
"""
import asyncio
import random
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import aiohttp
from loguru import logger


class ProxyType(Enum):
    """Типы прокси"""
    HTTP = "http"
    HTTPS = "https"
    SOCKS4 = "socks4"
    SOCKS5 = "socks5"


class ProxyStatus(Enum):
    """Статус прокси"""
    ACTIVE = "active"
    CHECKING = "checking"
    DEAD = "dead"
    RATE_LIMITED = "rate_limited"
    COOLDOWN = "cooldown"


@dataclass
class ProxyConfig:
    """Конфигурация прокси"""
    host: str
    port: int
    username: Optional[str] = None
    password: Optional[str] = None
    proxy_type: ProxyType = ProxyType.HTTPS
    
    @property
    def url(self) -> str:
        """Полный URL прокси"""
        if self.username and self.password:
            return f"{self.proxy_type.value}://{self.username}:{self.password}@{self.host}:{self.port}"
        return f"{self.proxy_type.value}://{self.host}:{self.port}"
    
    @property
    def server(self) -> str:
        """Сервер без авторизации (для Playwright)"""
        return f"{self.proxy_type.value}://{self.host}:{self.port}"


@dataclass
class ProxyProfile:
    """Профиль прокси с метаданными"""
    id: str
    config: ProxyConfig
    
    # Geo информация
    country: str
    city: str
    latitude: float = 0.0
    longitude: float = 0.0
    
    # Статистика
    status: ProxyStatus = ProxyStatus.ACTIVE
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_checked: Optional[datetime] = None
    last_used: Optional[datetime] = None
    
    # Метрики
    success_count: int = 0
    fail_count: int = 0
    avg_response_time: float = 0.0
    
    # Ротация
    rotation_interval: timedelta = field(default=timedelta(minutes=30))
    next_rotation: Optional[datetime] = None
    
    # Привязка к аккаунту
    account_id: Optional[str] = None
    
    @property
    def is_rotated(self) -> bool:
        """Проверка необходимости ротации"""
        if self.next_rotation is None:
            return False
        return datetime.utcnow() >= self.next_rotation
    
    @property
    def reliability(self) -> float:
        """Надежность прокси (0.0 - 1.0)"""
        total = self.success_count + self.fail_count
        if total == 0:
            return 1.0
        return self.success_count / total
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "host": self.config.host,
            "port": self.config.port,
            "country": self.country,
            "city": self.city,
            "status": self.status.value,
            "reliability": self.reliability,
            "account_id": self.account_id
        }


class ProxyChecker:
    """Проверка работоспособности прокси"""
    
    # Тестовые URL
    TEST_URLS = [
        "https://api.ipify.org?format=json",
        "https://httpbin.org/ip",
        "https://ifconfig.me/ip"
    ]
    
    CHECK_TIMEOUT = 10  # секунд
    
    async def check_proxy(self, proxy: ProxyConfig) -> tuple[bool, float, Optional[str]]:
        """
        Проверка прокси
        
        Args:
            proxy: Конфигурация прокси
        
        Returns:
            (успех, время ответа, IP прокси)
        """
        start_time = datetime.utcnow()
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    random.choice(self.TEST_URLS),
                    proxy=proxy.url,
                    timeout=aiohttp.ClientTimeout(total=self.CHECK_TIMEOUT)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        # Извлечение IP из ответа
                        proxy_ip = self._extract_ip(data)
                        elapsed = (datetime.utcnow() - start_time).total_seconds()
                        return True, elapsed, proxy_ip
                    else:
                        return False, 0, None
                        
        except asyncio.TimeoutError:
            logger.debug(f"Proxy {proxy.host}:{proxy.port} timeout")
            return False, 0, None
        except Exception as e:
            logger.debug(f"Proxy check error: {e}")
            return False, 0, None
    
    def _extract_ip(self, data: Dict) -> Optional[str]:
        """Извлечение IP из ответа API"""
        # ipify
        if "ip" in data:
            return data["ip"]
        # httpbin
        if "origin" in data:
            return data["origin"]
        return None


class ProxyManager:
    """
    Менеджер управления прокси
    Ротация, Geo-Match, привязка к аккаунтам
    """
    
    def __init__(self, check_interval: int = 300):
        self.profiles: Dict[str, ProxyProfile] = {}
        self.checker = ProxyChecker()
        self.check_interval = check_interval  # секунд
        self._check_task: Optional[asyncio.Task] = None
    
    def add_proxy(
        self,
        proxy_id: str,
        host: str,
        port: int,
        country: str,
        city: str,
        username: Optional[str] = None,
        password: Optional[str] = None,
        proxy_type: ProxyType = ProxyType.HTTPS,
        rotation_minutes: int = 30
    ) -> ProxyProfile:
        """
        Добавление прокси
        
        Args:
            proxy_id: Уникальный ID
            host: Хост
            port: Порт
            country: Страна (RU, DE, TR, etc.)
            city: Город
            username: Логин
            password: Пароль
            proxy_type: Тип прокси
            rotation_minutes: Интервал ротации в минутах
        
        Returns:
            ProxyProfile
        """
        config = ProxyConfig(
            host=host,
            port=port,
            username=username,
            password=password,
            proxy_type=proxy_type
        )
        
        profile = ProxyProfile(
            id=proxy_id,
            config=config,
            country=country,
            city=city,
            next_rotation=datetime.utcnow() + timedelta(minutes=rotation_minutes)
        )
        
        self.profiles[proxy_id] = profile
        logger.info(f"Добавлен прокси {proxy_id}: {country}/{city} ({host}:{port})")
        
        return profile
    
    def remove_proxy(self, proxy_id: str):
        """Удаление прокси"""
        if proxy_id in self.profiles:
            del self.profiles[proxy_id]
            logger.info(f"Удален прокси {proxy_id}")
    
    def get_proxy(self, proxy_id: str) -> Optional[ProxyProfile]:
        """Получение прокси по ID"""
        return self.profiles.get(proxy_id)
    
    def get_proxy_for_account(self, account_id: str) -> Optional[ProxyProfile]:
        """Получение прокси для аккаунта"""
        for profile in self.profiles.values():
            if profile.account_id == account_id and profile.status == ProxyStatus.ACTIVE:
                return profile
        return None
    
    def bind_proxy_to_account(self, proxy_id: str, account_id: str):
        """Привязка прокси к аккаунту"""
        profile = self.get_proxy(proxy_id)
        if profile:
            profile.account_id = account_id
            logger.info(f"Прокси {proxy_id} привязан к аккаунту {account_id}")
        else:
            logger.warning(f"Прокси {proxy_id} не найден")
    
    def geo_match(
        self,
        country: str,
        city: Optional[str] = None,
        min_reliability: float = 0.8
    ) -> Optional[ProxyProfile]:
        """
        Подбор прокси по гео-параметрам
        
        Args:
            country: Страна
            city: Город (опционально)
            min_reliability: Минимальная надежность
        
        Returns:
            Лучший подходящий ProxyProfile
        """
        candidates = []
        
        for profile in self.profiles.values():
            # Проверка статуса
            if profile.status != ProxyStatus.ACTIVE:
                continue
            
            # Проверка надежности
            if profile.reliability < min_reliability:
                continue
            
            # Проверка страны
            if profile.country.upper() != country.upper():
                continue
            
            # Проверка города (если указан)
            if city and profile.city.upper() != city.upper():
                continue
            
            candidates.append(profile)
        
        if not candidates:
            logger.warning(f"Не найдено прокси для {country}/{city}")
            return None
        
        # Выбор лучшего по надежности и времени ответа
        best = max(candidates, key=lambda p: (p.reliability, -p.avg_response_time))
        logger.debug(f"Geo-Match: {best.country}/{best.city} (reliability: {best.reliability:.2f})")
        
        return best
    
    def get_random_active_proxy(self, exclude_countries: List[str] = None) -> Optional[ProxyProfile]:
        """
        Получение случайного активного прокси
        
        Args:
            exclude_countries: Страны для исключения
        
        Returns:
            ProxyProfile
        """
        exclude_countries = exclude_countries or []
        
        candidates = [
            p for p in self.profiles.values()
            if p.status == ProxyStatus.ACTIVE
            and p.country not in exclude_countries
            and not p.is_rotated
        ]
        
        if not candidates:
            return None
        
        return random.choice(candidates)
    
    async def rotate_proxy(self, proxy_id: str) -> bool:
        """
        Ротация прокси (пометка на замену)
        
        Args:
            proxy_id: ID прокси
        
        Returns:
            True если успешно
        """
        profile = self.get_proxy(proxy_id)
        if not profile:
            return False
        
        # Помечаем для ротации
        profile.next_rotation = datetime.utcnow()
        profile.last_used = None
        
        logger.info(f"Прокси {proxy_id} помечен на ротацию")
        return True
    
    async def check_all_proxies(self):
        """Проверка всех прокси"""
        logger.info(f"Начата проверка {len(self.profiles)} прокси...")
        
        tasks = []
        for profile in self.profiles.values():
            profile.status = ProxyStatus.CHECKING
            tasks.append(self._check_single_proxy(profile))
        
        await asyncio.gather(*tasks)
        
        stats = {
            "active": sum(1 for p in self.profiles.values() if p.status == ProxyStatus.ACTIVE),
            "dead": sum(1 for p in self.profiles.values() if p.status == ProxyStatus.DEAD),
            "rate_limited": sum(1 for p in self.profiles.values() if p.status == ProxyStatus.RATE_LIMITED)
        }
        
        logger.info(f"Проверка завершена: {stats}")
    
    async def _check_single_proxy(self, profile: ProxyProfile):
        """Проверка одного прокси"""
        success, response_time, proxy_ip = await self.checker.check_proxy(profile.config)
        
        profile.last_checked = datetime.utcnow()
        
        if success:
            profile.status = ProxyStatus.ACTIVE
            profile.success_count += 1
            # Обновление среднего времени ответа
            profile.avg_response_time = (
                (profile.avg_response_time * (profile.success_count - 1) + response_time)
                / profile.success_count
            )
            logger.debug(f"✓ {profile.id}: {response_time:.2f}s")
        else:
            profile.fail_count += 1
            if profile.fail_count >= 3:
                profile.status = ProxyStatus.DEAD
                logger.warning(f"✗ {profile.id}: DEAD (failures: {profile.fail_count})")
            else:
                profile.status = ProxyStatus.CHECKING
                logger.debug(f"✗ {profile.id}: failed ({profile.fail_count})")
    
    def start_auto_check(self):
        """Запуск автоматической проверки"""
        async def check_loop():
            while True:
                await self.check_all_proxies()
                await asyncio.sleep(self.check_interval)
        
        self._check_task = asyncio.create_task(check_loop())
        logger.info(f"Запущена автопроверка прокси (интервал: {self.check_interval}s)")
    
    def stop_auto_check(self):
        """Остановка автоматической проверки"""
        if self._check_task:
            self._check_task.cancel()
            self._check_task = None
            logger.info("Автопроверка прокси остановлена")
    
    def get_stats(self) -> Dict[str, Any]:
        """Статистика по прокси"""
        total = len(self.profiles)
        active = sum(1 for p in self.profiles.values() if p.status == ProxyStatus.ACTIVE)
        dead = sum(1 for p in self.profiles.values() if p.status == ProxyStatus.DEAD)
        
        avg_reliability = (
            sum(p.reliability for p in self.profiles.values()) / total if total > 0 else 0
        )
        
        countries = {}
        for p in self.profiles.values():
            countries[p.country] = countries.get(p.country, 0) + 1
        
        return {
            "total": total,
            "active": active,
            "dead": dead,
            "avg_reliability": avg_reliability,
            "countries": countries
        }
    
    def export_proxies(self) -> List[Dict[str, Any]]:
        """Экспорт всех прокси"""
        return [p.to_dict() for p in self.profiles.values()]
    
    def import_proxies(self, proxies_data: List[Dict[str, Any]]):
        """Импорт прокси из данных"""
        for data in proxies_data:
            self.add_proxy(
                proxy_id=data["id"],
                host=data["host"],
                port=data["port"],
                country=data["country"],
                city=data.get("city", "Unknown"),
                username=data.get("username"),
                password=data.get("password"),
                rotation_minutes=data.get("rotation_minutes", 30)
            )
        logger.info(f"Импортировано {len(proxies_data)} прокси")


# Глобальный менеджер
proxy_manager = ProxyManager()
