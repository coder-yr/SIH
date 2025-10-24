"""
Core application settings and configuration (Pydantic v2)
"""
from typing import List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""

    # Project info
    PROJECT_NAME: str = "DPR Quality Assessment System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False

    # Database settings
    MONGODB_URL: str = "mongodb://127.0.0.1:27017"
    MONGODB_NAME: str = "dpr_assessment"

    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]

    # Database URLs
    DATABASE_URL: str = "postgresql://postgres:password@localhost/dpr_assessment"
    MONGODB_URL: str = "mongodb://127.0.0.1:27017"
    REDIS_URL: str = "redis://localhost:6379"

    # Database names
    POSTGRES_DB: str = "dpr_assessment"
    MONGODB_DB: str = "dpr_documents"

    # File upload settings
    MAX_FILE_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER: str = "uploads"
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".doc", ".docx", ".txt"]

    # AI Model settings
    MODEL_CACHE_DIR: str = "ai_models/cache"
    HUGGINGFACE_CACHE_DIR: str = "ai_models/transformers"

    # Language support
    SUPPORTED_LANGUAGES: List[str] = ["en", "hi", "as"]  # English, Hindi, Assamese
    DEFAULT_LANGUAGE: str = "en"

    # Email settings (for notifications)
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None

    # Pydantic v2 config
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

    # Convert comma-separated env var to list for ALLOWED_HOSTS
    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(",") if host.strip()]
        return v


# Global settings instance
settings = Settings()