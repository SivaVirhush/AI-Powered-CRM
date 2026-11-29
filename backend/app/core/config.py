from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_environment: Literal['development', 'demo', 'production'] = 'production'
    database_url: str
    jwt_secret: str = Field(min_length=32)
    token_minutes: int = Field(default=60, ge=5, le=480)


@lru_cache
def settings() -> Settings:
    return Settings()
