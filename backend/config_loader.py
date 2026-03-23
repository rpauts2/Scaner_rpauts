"""
Configuration Module
Загрузка настроек из .env файла
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем .env файл
load_dotenv()


class Config:
    """Конфигурация системы"""
    
    # Telegram
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # Pinnacle API
    PINNACLE_API_KEY = os.getenv("PINNACLE_API_KEY", "")
    
    # Captcha Solvers
    TWOCAPTCHA_KEY = os.getenv("TWOCAPTCHA_KEY", "")
    ANTICAPTCHA_KEY = os.getenv("ANTICAPTCHA_KEY", "")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/ghost_imperium.db")
    
    # Redis
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")
    
    # Secret Key
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
    
    # Debug Mode
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
    
    # API Server
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "5000"))
    
    # Bookmakers
    BOOKMAKERS = {
        "marathon": {
            "login": os.getenv("MARATHON_LOGIN", ""),
            "password": os.getenv("MARATHON_PASSWORD", "")
        },
        "fonbet": {
            "login": os.getenv("FONBET_LOGIN", ""),
            "password": os.getenv("FONBET_PASSWORD", "")
        },
        "pinnacle": {
            "login": os.getenv("PINNACLE_LOGIN", ""),
            "password": os.getenv("PINNACLE_PASSWORD", "")
        }
    }
    
    # Proxy
    PROXY = {
        "host": os.getenv("PROXY_HOST", ""),
        "port": os.getenv("PROXY_PORT", ""),
        "login": os.getenv("PROXY_LOGIN", ""),
        "password": os.getenv("PROXY_PASSWORD", "")
    }
    
    @classmethod
    def validate(cls) -> tuple[bool, list[str]]:
        """
        Проверка конфигурации
        
        Returns:
            (valid, errors)
        """
        errors = []
        
        # Проверка секретного ключа
        if cls.SECRET_KEY == "change-me-in-production":
            errors.append("⚠️ SECRET_KEY не изменен! Измените в .env файле")
        
        # Проверка Telegram (если включен)
        if cls.TELEGRAM_TOKEN and not cls.TELEGRAM_TOKEN.startswith("YOUR_"):
            if not cls.TELEGRAM_CHAT_ID:
                errors.append("⚠️ TELEGRAM_CHAT_ID не указан")
        
        # Проверка БК
        for bk_name, creds in cls.BOOKMAKERS.items():
            if creds["login"] and not creds["password"]:
                errors.append(f"⚠️ {bk_name}: указан логин без пароля")
        
        return len(errors) == 0, errors
    
    @classmethod
    def get_bookmaker_credentials(cls, bookmaker: str) -> tuple[str, str]:
        """Получить логин/пароль для БК"""
        creds = cls.BOOKMAKERS.get(bookmaker, {})
        return creds.get("login", ""), creds.get("password", "")
    
    @classmethod
    def is_debug(cls) -> bool:
        """Режим отладки включен"""
        return cls.DEBUG
    
    @classmethod
    def to_dict(cls) -> dict:
        """Конфигурация как словарь (без секретов!)"""
        return {
            "debug": cls.DEBUG,
            "api_port": cls.API_PORT,
            "telegram_enabled": bool(cls.TELEGRAM_TOKEN and not cls.TELEGRAM_TOKEN.startswith("YOUR_")),
            "bookmakers_configured": [
                bk for bk, creds in cls.BOOKMAKERS.items()
                if creds.get("login")
            ],
            "proxy_configured": bool(cls.PROXY.get("host"))
        }


# Глобальный экземпляр
config = Config()
