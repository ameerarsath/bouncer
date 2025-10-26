"""
Production configuration for enterprise deployment
"""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings"""

    # Application
    app_name: str = "SecureGuard Enterprise"
    app_version: str = "1.0.0"
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"

    # Security
    secret_key: str = os.getenv("SECRET_KEY", "CHANGE_ME_IN_PRODUCTION")
    algorithm: str = "HS256"

    # JWT Token Configuration
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # Rate Limiting
    rate_limit_attempts: int = int(os.getenv("RATE_LIMIT_ATTEMPTS", "5"))
    rate_limit_window_minutes: int = int(os.getenv("RATE_LIMIT_WINDOW_MINUTES", "1"))

    # CORS Configuration
    allowed_origins: List[str] = [
        os.getenv("FRONTEND_URL", "http://localhost:3000"),
        "http://localhost:3004",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3004",
    ]

    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./production.db")

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")

    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    log_file: str = os.getenv("LOG_FILE", "logs/app.log")

    # Monitoring
    enable_health_checks: bool = os.getenv("ENABLE_HEALTH_CHECKS", "true").lower() == "true"

    # Password Policy
    password_min_length: int = int(os.getenv("PASSWORD_MIN_LENGTH", "12"))
    password_require_uppercase: bool = os.getenv("PASSWORD_REQUIRE_UPPERCASE", "true").lower() == "true"
    password_require_lowercase: bool = os.getenv("PASSWORD_REQUIRE_LOWERCASE", "true").lower() == "true"
    password_require_numbers: bool = os.getenv("PASSWORD_REQUIRE_NUMBERS", "true").lower() == "true"
    password_require_symbols: bool = os.getenv("PASSWORD_REQUIRE_SYMBOLS", "true").lower() == "true"

    # Session Management
    max_concurrent_sessions: int = int(os.getenv("MAX_CONCURRENT_SESSIONS", "5"))

    # Audit Logging
    enable_audit_logging: bool = os.getenv("ENABLE_AUDIT_LOGGING", "true").lower() == "true"
    audit_log_file: str = os.getenv("AUDIT_LOG_FILE", "logs/audit.log")

    # Feature Flags
    enable_mfa: bool = os.getenv("ENABLE_MFA", "true").lower() == "true"
    enable_api_key_auth: bool = os.getenv("ENABLE_API_KEY_AUTH", "false").lower() == "true"
    enable_webhooks: bool = os.getenv("ENABLE_WEBHOOKS", "false").lower() == "true"
    enable_email_notifications: bool = os.getenv("ENABLE_EMAIL_NOTIFICATIONS", "false").lower() == "true"

    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()