"""
Конфигурация приложения
"""
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings
from typing import List


class RedisConfig(BaseModel):
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: str | None = None


class ServerConfig(BaseModel):
    reference_bookmaker: str = "pinnacle"
    update_interval: float = 1.0
    min_profitability: float = 1.0
    max_odds_threshold: float = 5.0


class ParsersConfig(BaseModel):
    enabled: List[str] = ["pinnacle", "marathon", "fonbet", "olimp"]


class DesktopConfig(BaseModel):
    auto_bet: bool = False
    anti_detect: bool = True
    mouse_simulation: bool = True


class Config(BaseSettings):
    redis: RedisConfig = Field(default_factory=RedisConfig)
    server: ServerConfig = Field(default_factory=ServerConfig)
    parsers: ParsersConfig = Field(default_factory=ParsersConfig)
    desktop: DesktopConfig = Field(default_factory=DesktopConfig)

    class Config:
        env_file = ".env"
        env_nested_delimiter = "__"
        extra = "ignore"


def load_config() -> Config:
    """Загрузка конфигурации"""
    return Config()
