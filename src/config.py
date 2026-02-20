"""
Production configuration management for ECO_PACK_AI
Supports multiple environments (dev, staging, production)
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from enum import Enum


class Environment(str, Enum):
    """Application environment"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """Production-grade application settings"""

    # Environment
    ENV: Environment = Environment.DEVELOPMENT
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # API Configuration
    API_VERSION: str = "v1"
    API_TITLE: str = "EcoPackAI Decision Intelligence API"
    API_DESCRIPTION: str = "Enterprise-grade sustainable packaging optimization platform"
    API_DOCS_URL: Optional[str] = "/docs" if DEBUG else None

    # Database
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "ecopack_ai"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "password"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DATABASE_URL: Optional[str] = None

    # Authentication & Security
    API_KEY: str = "your-secret-api-key-change-in-production"
    JWT_SECRET_KEY: str = "your-jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # Model Configuration
    MODEL_VERSION: str = "1.0.0"
    FEATURE_STORE_PATH: str = "models/feature_store"
    MODEL_REGISTRY_PATH: str = "models/registry"
    EXPLAINABILITY_ENABLED: bool = True
    SHAP_SAMPLE_SIZE: int = 100

    # Optimization Engine
    OPTIMIZATION_TIMEOUT_SECONDS: int = 30
    MAX_PARALLEL_SCENARIOS: int = 5
    ENSEMBLE_VOTING_RATIO: float = 0.6

    # Feature Flags
    ENABLE_SCENARIO_SIMULATION: bool = True
    ENABLE_ANALYTICS: bool = True
    ENABLE_DRIFT_DETECTION: bool = True

    # Cache
    CACHE_ENABLED: bool = True
    CACHE_TTL_SECONDS: int = 3600

    # Pagination
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 1000

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 100

    class Config:
        """Pydantic config"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    def get_database_url(self) -> str:
        """Construct database URL"""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    def is_production(self) -> bool:
        """Check if running in production"""
        return self.ENV == Environment.PRODUCTION

    def is_development(self) -> bool:
        """Check if running in development"""
        return self.ENV == Environment.DEVELOPMENT


# Load settings
settings = Settings()
