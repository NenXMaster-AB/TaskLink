"""Application configuration using pydantic-settings."""
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="TASKLINK_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./tasklink.db",
        description="Database connection URL"
    )

    # CORS
    CORS_ORIGINS: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://localhost:5173",  # Vite dev server
            "http://localhost:8080"
        ],
        description="Allowed CORS origins"
    )

    # Security
    SECRET_KEY: str = Field(
        default="CHANGE-ME-IN-PRODUCTION-USE-RANDOM-SECRET",
        description="Secret key for JWT signing"
    )
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm (deprecated - Auth0 uses RS256)")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=15, description="Access token expiration")
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, description="Refresh token expiration")

    # Auth0 Configuration
    AUTH0_DOMAIN: str = Field(default="", description="Auth0 domain (e.g., tasklink.us.auth0.com)")
    AUTH0_CLIENT_ID: str = Field(default="", description="Auth0 application client ID")
    AUTH0_CLIENT_SECRET: str = Field(default="", description="Auth0 application client secret")
    AUTH0_API_IDENTIFIER: str = Field(
        default="https://api.tasklink.local",
        description="Auth0 API identifier/audience"
    )
    AUTH0_ALGORITHMS: List[str] = Field(
        default_factory=lambda: ["RS256"],
        description="JWT algorithms for Auth0 token validation"
    )

    # Frontend
    FRONTEND_URL: str = Field(
        default="http://localhost:3000",
        description="Frontend URL for Auth0 redirects"
    )

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = Field(default=True, description="Enable rate limiting")
    RATE_LIMIT_AUTH: str = Field(default="5/minute", description="Rate limit for auth endpoints")
    RATE_LIMIT_TASKS: str = Field(default="30/minute", description="Rate limit for task endpoints")
    RATE_LIMIT_PAIRING: str = Field(default="10/minute", description="Rate limit for pairing endpoints")

    # Redis (for rate limiting and caching)
    REDIS_URL: str = Field(default="redis://localhost:6379/0", description="Redis connection URL")

    # Pairing
    PAIRING_CODE_EXPIRE_MINUTES: int = Field(default=15, description="Pairing code expiration")
    PAIRING_MAX_ATTEMPTS: int = Field(default=5, description="Max pairing attempts")

    # Security Headers
    ENABLE_SECURITY_HEADERS: bool = Field(default=True, description="Enable security headers")

    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    LOG_FORMAT: str = Field(default="json", description="Logging format (json or text)")

    # Environment
    ENVIRONMENT: str = Field(default="development", description="Environment (development, staging, production)")
    DEBUG: bool = Field(default=True, description="Debug mode")

    # OAuth (to be configured later)
    GOOGLE_CLIENT_ID: str = Field(default="", description="Google OAuth client ID")
    GOOGLE_CLIENT_SECRET: str = Field(default="", description="Google OAuth client secret")
    GITHUB_CLIENT_ID: str = Field(default="", description="GitHub OAuth client ID")
    GITHUB_CLIENT_SECRET: str = Field(default="", description="GitHub OAuth client secret")


# Global settings instance
settings = Settings()
