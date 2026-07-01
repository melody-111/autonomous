import os
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Search settings
    DEFAULT_TIMEOUT_MS: int = 30000
    MAX_CONCURRENT_REQUESTS: int = 5
    
    # Export settings
    OUTPUT_DIR: str = "data"
    DEFAULT_FILENAME: str = "output.xlsx"
    
    # Optional APIs (could be used if Playwright isn't working well)
    # GOOGLE_MAPS_API_KEY: Optional[str] = None
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

settings = Settings()
