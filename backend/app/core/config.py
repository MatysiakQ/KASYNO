from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url: str = "postgresql+psycopg://kasyno:local-test-password@localhost:5433/kasyno_test"
    session_ttl_seconds: int = Field(default=3600, ge=60, le=86400)
    cors_origins: list[str] = ["http://localhost:5173"]
    # Saldo startowe nowego konta w groszach; wysokość do ustalenia przez zespół (wiki: Ekonomia).
    starting_balance_grosz: int = Field(default=0, ge=0, le=100_000_000)


@lru_cache
def get_settings() -> Settings:
    return Settings()