from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "2Care AI"
    app_env: str = "development"
    secret_key: str = "change-me"

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/twocare_db"
    redis_url: str = "redis://localhost:6379/0"

    whisper_model: str = "base"
    tts_provider: str = "gtts"

    session_ttl: int = 3600

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
