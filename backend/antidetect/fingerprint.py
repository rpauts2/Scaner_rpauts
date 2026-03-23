"""
Advanced Anti-Detect Module
Скрытые паттерны для обхода антифрод-систем букмекеров
"""
import asyncio
import random
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from loguru import logger
from playwright.async_api import Page


@dataclass
class FingerprintProfile:
    """
    Профиль цифрового отпечатка
    Каждый профиль = уникальный «ноутбук» для БК
    """
    # Browser
    user_agent: str
    platform: str
    languages: List[str]
    
    # Screen
    screen_width: int
    screen_height: int
    avail_width: int
    avail_height: int
    color_depth: int
    device_pixel_ratio: float
    
    # Hardware
    hardware_concurrency: int
    device_memory: int  # GB
    max_touch_points: int
    
    # WebGL
    webgl_vendor: str
    webgl_renderer: str
    webgl_version: str
    
    # Audio Context
    audio_fingerprint: float
    
    # Geo
    timezone: str
    latitude: float
    longitude: float
    geolocation_accuracy: float
    
    # WebRTC
    webrtc_leak_protection: bool
    local_ip_override: Optional[str] = None
    
    # Canvas
    canvas_fingerprint: str = field(default_factory=lambda: "")
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_agent": self.user_agent,
            "platform": self.platform,
            "languages": self.languages,
            "screen": {
                "width": self.screen_width,
                "height": self.screen_height,
                "avail_width": self.avail_width,
                "avail_height": self.avail_height,
                "color_depth": self.color_depth,
                "device_pixel_ratio": self.device_pixel_ratio
            },
            "hardware": {
                "concurrency": self.hardware_concurrency,
                "memory": self.device_memory,
                "touch_points": self.max_touch_points
            },
            "webgl": {
                "vendor": self.webgl_vendor,
                "renderer": self.webgl_renderer,
                "version": self.webgl_version
            },
            "audio": self.audio_fingerprint,
            "geo": {
                "timezone": self.timezone,
                "latitude": self.latitude,
                "longitude": self.longitude,
                "accuracy": self.geolocation_accuracy
            },
            "webrtc": {
                "protection": self.webrtc_leak_protection,
                "local_ip": self.local_ip_override
            },
            "canvas": self.canvas_fingerprint
        }


class FingerprintGenerator:
    """Генератор реалистичных цифровых отпечатков"""
    
    # Реалистичные User Agents (2024-2025)
    USER_AGENTS = [
        # Windows Chrome
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        # Windows Firefox
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:122.0) Gecko/20100101 Firefox/122.0",
        # macOS Chrome
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        # macOS Safari
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    ]
    
    # Платформы
    PLATFORMS = {
        "Windows": "Win32",
        "macOS": "MacIntel",
        "Linux": "Linux x86_64"
    }
    
    # Языки (по гео)
    LANGUAGES = {
        "RU": ["ru-RU", "ru", "en-US", "en"],
        "EN": ["en-US", "en", "es-US", "es"],
        "DE": ["de-DE", "de", "en-US", "en"],
        "ES": ["es-ES", "es", "en-US", "en"],
        "TR": ["tr-TR", "tr", "en-US", "en"],
    }
    
    # Timezones по городам
    TIMEZONES = {
        "Moscow": ("Europe/Moscow", 55.7558, 37.6173),
        "Saint Petersburg": ("Europe/Moscow", 59.9343, 30.3351),
        "London": ("Europe/London", 51.5074, -0.1278),
        "Berlin": ("Europe/Berlin", 52.5200, 13.4050),
        "Madrid": ("Europe/Madrid", 40.4168, -3.7038),
        "Istanbul": ("Europe/Istanbul", 41.0082, 28.9784),
        "New York": ("America/New_York", 40.7128, -74.0060),
    }
    
    # WebGL вендоры и рендереры
    WEBGL_CONFIGS = [
        {
            "vendor": "Intel Inc.",
            "renderer": "Intel Iris OpenGL Engine",
            "version": "4.1 Intel(R) Iris(TM) Graphics 6100"
        },
        {
            "vendor": "NVIDIA Corporation",
            "renderer": "NVIDIA GeForce GTX 1060/PCIe/SSE2",
            "version": "4.6.0 NVIDIA 536.23"
        },
        {
            "vendor": "ATI Technologies Inc.",
            "renderer": "AMD Radeon Pro 560 OpenGL Engine",
            "version": "4.1 ATI-4.6.17"
        },
        {
            "vendor": "Google Inc.",
            "renderer": "ANGLE (NVIDIA, NVIDIA GeForce GTX 1060 Direct3D11 vs_5_0 ps_5_0)",
            "version": "WebGL 1.0 (OpenGL ES 2.0 Chromium)"
        },
    ]
    
    # Разрешения экранов (популярные)
    SCREEN_RESOLUTIONS = [
        (1920, 1080, 1.0),
        (1366, 768, 1.0),
        (1536, 864, 1.25),
        (1440, 900, 1.0),
        (2560, 1440, 1.0),
        (1920, 1200, 1.0),
        (1280, 720, 1.0),
        # MacBook
        (1440, 900, 2.0),  # Retina
        (1680, 1050, 2.0),
        (2560, 1600, 2.0),
    ]
    
    # Audio Context fingerprint (случайный шум)
    @staticmethod
    def _generate_audio_fingerprint() -> float:
        return random.uniform(0.0001, 0.001)
    
    # Canvas fingerprint (хэш)
    @staticmethod
    def _generate_canvas_fingerprint() -> str:
        import hashlib
        random_data = str(random.random())
        return hashlib.md5(random_data.encode()).hexdigest()[:16]
    
    def generate(self, country: str = "RU", city: str = "Moscow") -> FingerprintProfile:
        """
        Генерация полного профиля отпечатка
        
        Args:
            country: Страна (RU, EN, DE, ES, TR)
            city: Город для геолокации
        
        Returns:
            FingerprintProfile
        """
        # Выбор случайного UA
        user_agent = random.choice(self.USER_AGENTS)
        
        # Определение платформы
        if "Windows" in user_agent:
            platform = "Win32"
        elif "Macintosh" in user_agent:
            platform = "MacIntel"
        else:
            platform = "Linux x86_64"
        
        # Языки
        languages = self.LANGUAGES.get(country, self.LANGUAGES["RU"])
        
        # Разрешение экрана
        screen = random.choice(self.SCREEN_RESOLUTIONS)
        screen_width, screen_height, dpr = screen
        
        # Hardware
        hardware_concurrency = random.choice([4, 6, 8, 12, 16])
        device_memory = random.choice([4, 8, 16, 32])
        
        # WebGL
        webgl_config = random.choice(self.WEBGL_CONFIGS)
        
        # Geo
        if city in self.TIMEZONES:
            timezone, lat, lon = self.TIMEZONES[city]
        else:
            timezone, lat, lon = self.TIMEZONES["Moscow"]
        
        # Небольшой рандом в координатах
        lat += random.uniform(-0.01, 0.01)
        lon += random.uniform(-0.01, 0.01)
        
        return FingerprintProfile(
            user_agent=user_agent,
            platform=platform,
            languages=languages,
            screen_width=screen_width,
            screen_height=screen_height,
            avail_width=int(screen_width * 0.95),
            avail_height=int(screen_height - 40),  # Вычет таскбара
            color_depth=random.choice([24, 30]),
            device_pixel_ratio=dpr,
            hardware_concurrency=hardware_concurrency,
            device_memory=device_memory,
            max_touch_points=0 if "Mac" in platform else random.choice([0, 5, 10]),
            webgl_vendor=webgl_config["vendor"],
            webgl_renderer=webgl_config["renderer"],
            webgl_version=webgl_config["version"],
            audio_fingerprint=self._generate_audio_fingerprint(),
            timezone=timezone,
            latitude=lat,
            longitude=lon,
            geolocation_accuracy=random.uniform(5, 50),  # метров
            webrtc_leak_protection=True,
            canvas_fingerprint=self._generate_canvas_fingerprint()
        )


class StealthEngine:
    """
    Движок применения stealth-паттернов к браузеру
    Интеграция с playwright-stealth
    """
    
    def __init__(self, profile: FingerprintProfile):
        self.profile = profile
    
    async def apply_stealth(self, page: Page):
        """
        Применение всех stealth-паттернов к странице
        
        Args:
            page: Playwright page объект
        """
        # 1. Скрытие webdriver флага
        await self._hide_webdriver(page)
        
        # 2. Подмена User-Agent и платформ
        await self._spoof_user_agent(page)
        
        # 3. Подмена languages
        await self._spoof_languages(page)
        
        # 4. Подмена screen параметров
        await self._spoof_screen(page)
        
        # 5. Подмена hardware
        await self._spoof_hardware(page)
        
        # 6. Подмена WebGL
        await self._spoof_webgl(page)
        
        # 7. Подмена Audio Context
        await self._spoof_audio(page)
        
        # 8. Подмена Canvas
        await self._spoof_canvas(page)
        
        # 9. Geo location
        await self._set_geolocation(page)
        
        # 10. WebRTC защита
        await self._protect_webrtc(page)
        
        logger.debug(f"Stealth применен: {self.profile.user_agent[:50]}...")
    
    async def _hide_webdriver(self, page: Page):
        """Скрытие navigator.webdriver"""
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
            
            // Скрытие navigator.plugins
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5]
            });
            
            // Скрытие navigator.languages массив
            Object.defineProperty(navigator, 'languages', {
                get: () => this._languages || ['en-US', 'en']
            });
        """)
    
    async def _spoof_user_agent(self, page: Page):
        """Подмена User-Agent"""
        # UA уже установлен через context, но добавим защиту
        await page.add_init_script(f"""
            Object.defineProperty(navigator, 'userAgent', {{
                get: () => '{self.profile.user_agent}'
            }});
            Object.defineProperty(navigator, 'platform', {{
                get: () => '{self.profile.platform}'
            }});
        """)
    
    async def _spoof_languages(self, page: Page):
        """Подмена языков"""
        langs_json = str(self.profile.languages).replace("'", '"')
        await page.add_init_script(f"""
            Object.defineProperty(navigator, 'languages', {{
                get: () => {langs_json}
            }});
        """)
    
    async def _spoof_screen(self, page: Page):
        """Подмена параметров экрана"""
        await page.add_init_script(f"""
            Object.defineProperty(screen, 'width', {{
                get: () => {self.profile.screen_width}
            }});
            Object.defineProperty(screen, 'height', {{
                get: () => {self.profile.screen_height}
            }});
            Object.defineProperty(screen, 'availWidth', {{
                get: () => {self.profile.avail_width}
            }});
            Object.defineProperty(screen, 'availHeight', {{
                get: () => {self.profile.avail_height}
            }});
            Object.defineProperty(screen, 'colorDepth', {{
                get: () => {self.profile.color_depth}
            }});
            Object.defineProperty(window, 'devicePixelRatio', {{
                get: () => {self.profile.device_pixel_ratio}
            }});
        """)
    
    async def _spoof_hardware(self, page: Page):
        """Подмена hardware параметров"""
        await page.add_init_script(f"""
            Object.defineProperty(navigator, 'hardwareConcurrency', {{
                get: () => {self.profile.hardware_concurrency}
            }});
            Object.defineProperty(navigator, 'deviceMemory', {{
                get: () => {self.profile.device_memory}
            }});
            Object.defineProperty(navigator, 'maxTouchPoints', {{
                get: () => {self.profile.max_touch_points}
            }});
        """)
    
    async def _spoof_webgl(self, page: Page):
        """Подмена WebGL параметров"""
        await page.add_init_script(f"""
            const getParameter = WebGLRenderingContext.prototype.getParameter;
            WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                if (parameter === 37445) {{
                    return '{self.profile.webgl_vendor}';
                }}
                if (parameter === 37446) {{
                    return '{self.profile.webgl_renderer}';
                }}
                return getParameter.call(this, parameter);
            }};
            
            // Подмена unmasked vendor/version
            const debugInfo = WebGLRenderingContext.prototype.getExtension('WEBGL_debug_renderer_info');
            if (debugInfo) {{
                const getParameter = WebGLRenderingContext.prototype.getParameter;
                WebGLRenderingContext.prototype.getParameter = function(parameter) {{
                    if (parameter === debugInfo.UNMASKED_VENDOR_WEBGL) {{
                        return '{self.profile.webgl_vendor}';
                    }}
                    if (parameter === debugInfo.UNMASKED_RENDERER_WEBGL) {{
                        return '{self.profile.webgl_renderer}';
                    }}
                    return getParameter.call(this, parameter);
                }};
            }}
        """)
    
    async def _spoof_audio(self, page: Page):
        """Подмена Audio Context fingerprint"""
        await page.add_init_script(f"""
            const originalCreateContext = AudioContext.prototype.createAnalyser;
            AudioContext.prototype.createAnalyser = function() {{
                const analyser = originalCreateContext.call(this);
                const originalGetFloatFrequencyData = analyser.getFloatFrequencyData;
                analyser.getFloatFrequencyData = function(array) {{
                    const result = originalGetFloatFrequencyData.call(this, array);
                    for (let i = 0; i < array.length; i++) {{
                        array[i] += {self.profile.audio_fingerprint};
                    }}
                    return result;
                }};
                return analyser;
            }};
        """)
    
    async def _spoof_canvas(self, page: Page):
        """Подмена Canvas fingerprint"""
        await page.add_init_script(f"""
            const toBlob = HTMLCanvasElement.prototype.toBlob;
            const toDataURL = HTMLCanvasElement.prototype.toDataURL;
            const getImageData = CanvasRenderingContext2D.prototype.getImageData;
            
            let canvasFingerprint = '{self.profile.canvas_fingerprint}';
            
            HTMLCanvasElement.prototype.toBlob = function(...args) {{
                return toBlob.apply(this, args);
            }};
            
            HTMLCanvasElement.prototype.toDataURL = function(...args) {{
                return toDataURL.apply(this, args);
            }};
            
            CanvasRenderingContext2D.prototype.getImageData = function(...args) {{
                const imageData = getImageData.apply(this, args);
                // Минимальное искажение пикселей
                for (let i = 0; i < imageData.data.length; i += 4) {{
                    imageData.data[i] = (imageData.data[i] + canvasFingerprint.charCodeAt(i % 16)) % 256;
                }}
                return imageData;
            }};
        """)
    
    async def _set_geolocation(self, page: Page):
        """Установка геолокации"""
        await page.set_geolocation({
            "latitude": self.profile.latitude,
            "longitude": self.profile.longitude,
            "accuracy": self.profile.geolocation_accuracy
        })
    
    async def _protect_webrtc(self, page: Page):
        """WebRTC leak protection"""
        if self.profile.webrtc_leak_protection:
            await page.add_init_script("""
                // Блокировка WebRTC утечек
                const originalRTCPeerConnection = window.RTCPeerConnection;
                window.RTCPeerConnection = function(...args) {{
                    const pc = new originalRTCPeerConnection(...args);
                    pc.createDataChannel = () => null;
                    return pc;
                }};
            """)


class AntiDetectManager:
    """
    Менеджер антидетект профилей
    Создание, хранение и ротация профилей
    """
    
    def __init__(self, profiles_dir: str = "profiles"):
        self.profiles_dir = profiles_dir
        self.generator = FingerprintGenerator()
        self.active_profiles: Dict[str, FingerprintProfile] = {}
        self.stealth_engines: Dict[str, StealthEngine] = {}
    
    def create_profile(self, profile_id: str, country: str = "RU", city: str = "Moscow") -> FingerprintProfile:
        """
        Создание нового профиля
        
        Args:
            profile_id: Уникальный ID профиля
            country: Страна
            city: Город
        
        Returns:
            FingerprintProfile
        """
        profile = self.generator.generate(country, city)
        self.active_profiles[profile_id] = profile
        self.stealth_engines[profile_id] = StealthEngine(profile)
        
        logger.info(f"Создан профиль {profile_id}: {city}, {country}")
        return profile
    
    def get_profile(self, profile_id: str) -> Optional[FingerprintProfile]:
        """Получение профиля по ID"""
        return self.active_profiles.get(profile_id)
    
    def get_stealth_engine(self, profile_id: str) -> Optional[StealthEngine]:
        """Получение stealth движка для профиля"""
        return self.stealth_engines.get(profile_id)
    
    async def apply_profile_to_page(self, profile_id: str, page: Page):
        """Применение профиля к странице"""
        engine = self.get_stealth_engine(profile_id)
        if engine:
            await engine.apply_stealth(page)
        else:
            logger.warning(f"Профиль {profile_id} не найден")
    
    def rotate_profile(self, profile_id: str, country: str = "RU", city: str = "Moscow") -> FingerprintProfile:
        """
        Ротация профиля (создание нового с тем же ID)
        
        Args:
            profile_id: ID профиля для ротации
            country: Страна
            city: Город
        
        Returns:
            Новый FingerprintProfile
        """
        old_profile = self.active_profiles.get(profile_id)
        if old_profile:
            logger.info(f"Ротация профиля {profile_id}")
        
        return self.create_profile(profile_id, country, city)
    
    def export_profile(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """Экспорт профиля в словарь"""
        profile = self.get_profile(profile_id)
        if profile:
            return profile.to_dict()
        return None
    
    def save_profile_to_file(self, profile_id: str, filepath: str):
        """Сохранение профиля в файл"""
        import json
        profile_data = self.export_profile(profile_id)
        if profile_data:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(profile_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Профиль {profile_id} сохранен в {filepath}")
    
    def load_profile_from_file(self, profile_id: str, filepath: str) -> Optional[FingerprintProfile]:
        """Загрузка профиля из файла"""
        import json
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                profile_data = json.load(f)
            
            # Восстановление профиля из данных
            profile = FingerprintProfile(
                user_agent=profile_data["user_agent"],
                platform=profile_data["platform"],
                languages=profile_data["languages"],
                screen_width=profile_data["screen"]["width"],
                screen_height=profile_data["screen"]["height"],
                avail_width=profile_data["screen"]["avail_width"],
                avail_height=profile_data["screen"]["avail_height"],
                color_depth=profile_data["screen"]["color_depth"],
                device_pixel_ratio=profile_data["screen"]["device_pixel_ratio"],
                hardware_concurrency=profile_data["hardware"]["concurrency"],
                device_memory=profile_data["hardware"]["memory"],
                max_touch_points=profile_data["hardware"]["touch_points"],
                webgl_vendor=profile_data["webgl"]["vendor"],
                webgl_renderer=profile_data["webgl"]["renderer"],
                webgl_version=profile_data["webgl"]["version"],
                audio_fingerprint=profile_data["audio"],
                timezone=profile_data["geo"]["timezone"],
                latitude=profile_data["geo"]["latitude"],
                longitude=profile_data["geo"]["longitude"],
                geolocation_accuracy=profile_data["geo"]["accuracy"],
                webrtc_leak_protection=profile_data["webrtc"]["protection"],
                local_ip_override=profile_data["webrtc"].get("local_ip"),
                canvas_fingerprint=profile_data.get("canvas", "")
            )
            
            self.active_profiles[profile_id] = profile
            self.stealth_engines[profile_id] = StealthEngine(profile)
            
            logger.info(f"Профиль {profile_id} загружен из {filepath}")
            return profile
            
        except Exception as e:
            logger.error(f"Ошибка загрузки профиля: {e}")
            return None
