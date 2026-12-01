import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    APP_NAME: str = "NeuroOS"
    APP_VERSION: str = "1.0.0"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DEBUG: bool = True

    # Groq LLM API Configuration
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "qwen/qwen3.8-27b"  # Default working model on this key

    # Voice Engine Configuration
    VOICE_ENABLED: bool = True
    WAKE_WORD: str = "hey neuro"
    WAKE_WORD_ENABLED: bool = True
    TTS_VOICE_RATE: int = 175
    TTS_VOLUME: float = 0.9

    # Security & Path Restrictions
    SAFE_MODE: bool = True
    REQUIRE_CONFIRMATION_FOR_DELETION: bool = True
    ALLOWED_BASE_PATHS: List[str] = [
        str(BASE_DIR / "data"),
        str(Path.home() / "Downloads"),
        str(Path.home() / "Documents"),
        str(Path.home() / "Desktop"),
        str(BASE_DIR)
    ]

    # Storage & DB
    DATABASE_URL: str = f"sqlite:///{BASE_DIR}/data/neuroos.db"
    ML_MODELS_DIR: str = str(BASE_DIR / "backend" / "models" / "saved_models")
    DATA_DIR: str = str(BASE_DIR / "data")
    LOGS_DIR: str = str(BASE_DIR / "data" / "logs")
    DOCS_DIR: str = str(BASE_DIR / "data" / "documents")

    class Config:
        env_file = str(BASE_DIR / ".env")
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()

def reload_settings():
    global settings
    settings = Settings()
    return settings

