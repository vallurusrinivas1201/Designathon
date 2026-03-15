"""Configuration with environment variable support for privacy and security."""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Security - Never commit secrets; use env vars
    SECRET_KEY: str = "change-me-in-production-use-env-var"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # AI - Supports OpenAI or local Ollama
    OPENAI_API_KEY: str = ""
    AI_PROVIDER: str = "openai"  # openai | ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    
    # Privacy - Data never leaves without consent
    DATA_RETENTION_DAYS: int = 90
    ENCRYPT_USER_DATA: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
