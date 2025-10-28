"""
Application configuration using Pydantic Settings
"""
from typing import Any
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator, computed_field


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    APP_NAME: str = "Brokerage API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Database - Individual components
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "brokerage_db"
    DATABASE_USER: str = "brokerage"
    DATABASE_PASSWORD: str = "brokerage"

    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """Auto-construct DATABASE_URL from individual components"""
        return (
            f"postgresql+psycopg2://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}"
            f"@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )

    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    @computed_field
    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS_ORIGINS from comma-separated string to list"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # MFA Settings (Part I)
    MFA_ISSUER: str = "Brokerage App"
    MFA_ENCRYPTION_KEY: str = "change-this-to-32-byte-key-in-production"  # TODO: Use Fernet key

    # Webhook Settings (Part I)
    STRIPE_WEBHOOK_SECRET: str = ""  # Set in production
    PLAID_WEBHOOK_SECRET: str = ""  # Set in production
    BINANCE_WEBHOOK_SECRET: str = ""  # Set in production

    # Idempotency Settings (Part I)
    IDEMPOTENCY_KEY_EXPIRATION_HOURS: int = 24

    # Redis Settings (for rate limiting - Part II)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""


# Global settings instance
settings = Settings()


# TODO (Part II): Add environment-specific configurations
# - Separate configs for dev, staging, production
# - Use different DATABASE_URL for each environment
# - Different SECRET_KEY for each environment

# TODO (Part II): Add secrets management
# - Use AWS Secrets Manager or HashiCorp Vault
# - Don't store secrets in .env files in production
# - Rotate secrets periodically

# TODO (Part II): Add feature flags
# - Enable/disable MFA enforcement
# - Enable/disable specific payment providers
# - A/B testing configurations
