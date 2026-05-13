"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    ANTHROPIC_API_KEY: str
    MODEL: str = "claude-sonnet-4-20250514"
    MAX_TOKENS: int = 1024
    RATE_LIMIT_PER_MINUTE: int = 30
    LOG_LEVEL: str = "INFO"
    APP_NAME: str = "IT Assistant API"
    API_KEY: str | None = None
    CORS_ORIGINS: list[str] = ["*"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
