from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str

    # JWT Auth
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Business Rules
    OPTOUT_CREDIT_AMOUNT: int = 5
    NOSHOW_PENALTY_AMOUNT: int = 3

    # App Info
    APP_NAME: str = "MealWise"
    APP_VERSION: str = "1.0.0"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    """Cache settings so .env is only read once at startup."""
    return Settings()
