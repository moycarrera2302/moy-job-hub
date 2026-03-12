"""
MoyJobHub Configuration
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "MoyJobHub"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True

    # SQLite — lives in /data so it persists across container restarts
    DATABASE_PATH: str = str(Path(__file__).parent.parent.parent / "data" / "moyjobhub.db")
    DATABASE_URL: str = ""

    # Scraper settings
    SCRAPE_INTERVAL_HOURS: int = 6
    MAX_JOBS_PER_SCRAPE: int = 50

    # Target roles to search for
    TARGET_ROLES: list[str] = [
        "Associate Product Manager",
        "NPI Engineer",
        "New Product Introduction",
        "Product Development Engineer",
        "Business Analyst",
        "Technical Program Manager",
        "Product Manager entry level",
        "Hardware Product Manager",
    ]

    # Target locations
    TARGET_LOCATIONS: list[str] = [
        "United States",
        "Remote",
        "San Francisco",
        "San Jose",
        "Chicago",
        "New York",
        "Austin",
        "Seattle",
    ]

    # Stale contact threshold (days since last interaction)
    STALE_CONTACT_DAYS: int = 7

    # CORS
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    def model_post_init(self, __context):
        if not self.DATABASE_URL:
            self.DATABASE_URL = f"sqlite+aiosqlite:///{self.DATABASE_PATH}"

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
