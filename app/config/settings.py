"""
Application settings management.
Centralized configuration with environment variable support.
"""

import os
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import validator, Field


class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    
    url: str = Field(default="sqlite:///./data/resume_optimizer.db", env="DATABASE_URL")
    echo: bool = Field(default=False, env="DATABASE_ECHO")
    pool_size: int = Field(default=5, env="DATABASE_POOL_SIZE")
    max_overflow: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")
    
    @validator('url', pre=True)
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if v.startswith('sqlite'):
            return v
        if v.startswith('postgresql://') or v.startswith('postgres://'):
            return v
        raise ValueError("Invalid database URL format")
    
    class Config:
        env_prefix = "DATABASE_"
        extra = "ignore"


class JWTSettings(BaseSettings):
    """JWT authentication settings."""
    
    secret_key: str = Field(default="dev-secret-key-change-in-production", env="JWT_SECRET_KEY")
    algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")
    
    @validator('secret_key', pre=True)
    def validate_jwt_secret_key(cls, v):
        """Validate JWT secret key strength."""
        if not v:
            raise ValueError("JWT_SECRET_KEY must be set in environment variables")
        if len(v) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long")
        return v
    
    class Config:
        env_prefix = "JWT_"
        extra = "ignore"


class EmailSettings(BaseSettings):
    """Email configuration settings."""
    
    smtp_server: str = Field(default="smtp.gmail.com", env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_email: str = Field(default="", env="SMTP_EMAIL")
    smtp_password: str = Field(default="", env="SMTP_PASSWORD")
    smtp_use_tls: bool = Field(default=True, env="SMTP_USE_TLS")
    
    class Config:
        env_prefix = "SMTP_"
        extra = "ignore"


class AISettings(BaseSettings):
    """AI and ML model settings."""
    
    hf_model_name: str = Field(default="t5-small", env="HF_MODEL_NAME")
    hf_cache_dir: str = Field(default="./data/models", env="HF_CACHE_DIR")
    spacy_model: str = Field(default="en_core_web_sm", env="SPACY_MODEL")
    max_text_length: int = Field(default=50000, env="AI_MAX_TEXT_LENGTH")
    
    class Config:
        env_prefix = "AI_"
        extra = "ignore"


class SecuritySettings(BaseSettings):
    """Security configuration settings."""
    
    allowed_hosts: List[str] = Field(default=["*"], env="ALLOWED_HOSTS")
    cors_origins: List[str] = Field(default=[], env="CORS_ORIGINS")
    max_file_size: int = Field(default=10 * 1024 * 1024, env="MAX_FILE_SIZE")  # 10MB
    allowed_file_types: List[str] = Field(default=[".pdf", ".docx"], env="ALLOWED_FILE_TYPES")
    
    class Config:
        env_prefix = "SECURITY_"
        extra = "ignore"


class ApplicationSettings(BaseSettings):
    """Main application settings."""
    
    # Environment
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=True, env="DEBUG")
    
    # API Information
    title: str = Field(default="Smart Resume Optimizer & Job Matcher", env="API_TITLE")
    description: str = Field(default="AI-powered resume optimization and job matching platform", env="API_DESCRIPTION")
    version: str = Field(default="1.0.0", env="API_VERSION")
    
    # Directories
    upload_dir: str = Field(default="data/uploads", env="UPLOAD_DIR")
    export_dir: str = Field(default="data/exports", env="EXPORT_DIR")
    static_dir: str = Field(default="static", env="STATIC_DIR")
    log_dir: str = Field(default="data/logs", env="LOG_DIR")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        env="LOG_FORMAT"
    )
    
    # Background Tasks
    worker_timeout: int = Field(default=300, env="WORKER_TIMEOUT")  # 5 minutes
    max_workers: int = Field(default=4, env="MAX_WORKERS")
    
    @validator('debug', pre=True)
    def validate_debug_in_production(cls, v, values):
        """Auto-disable debug mode for production environments."""
        environment = values.get('environment', 'development')
        if environment == 'production':
            return False
        return v
    
    @validator('environment')
    def validate_environment(cls, v):
        """Validate environment value."""
        allowed_environments = ['development', 'testing', 'staging', 'production']
        if v not in allowed_environments:
            raise ValueError(f"Environment must be one of: {allowed_environments}")
        return v
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


class Settings:
    """Combined application settings."""
    
    def __init__(self):
        self.app = ApplicationSettings()
        self.database = DatabaseSettings()
        self.jwt = JWTSettings()
        self.email = EmailSettings()
        self.ai = AISettings()
        self.security = SecuritySettings()
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.app.environment == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.app.environment == "production"
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode."""
        return self.app.environment == "testing"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


def create_directories(settings: Optional[Settings] = None) -> None:
    """Create necessary application directories."""
    if settings is None:
        settings = get_settings()
    
    directories = [
        settings.app.upload_dir,
        settings.app.export_dir,
        settings.app.static_dir,
        f"{settings.app.static_dir}/charts",
        f"{settings.app.static_dir}/css",
        f"{settings.app.static_dir}/js",
        f"{settings.app.static_dir}/images",
        settings.app.log_dir,
        settings.ai.hf_cache_dir,
        "data",
        "data/uploads",
        "data/exports", 
        "data/logs",
        "data/models"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
