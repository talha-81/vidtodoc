# Configuration settings for the application

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from dotenv import load_dotenv

# Define paths
BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent
ENV_FILE = PROJECT_DIR / ".env"

# Load environment variables from .env file
if ENV_FILE.exists():
    load_dotenv(ENV_FILE)


class Settings(BaseSettings):
    # Application settings

    # API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Server settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    # CRITICAL: Must be False in production to prevent leaking sensitive information
    DEBUG: bool = False

    # AI Models
    WHISPER_MODEL: str = "tiny"
    GPT_MODEL: str = "gpt-4o-mini"

    # Video processing
    FRAME_INTERVAL: int = 10  # Extract frame every N seconds
    MAX_CANDIDATE_FRAMES: int = 8

    # Directories
    BASE_DIR: Path = BACKEND_DIR
    JOBS_DIR: Path = BASE_DIR / "jobs"

    # PDF settings
    PDF_PAGE_SIZE: str = "A4"
    PDF_MARGIN: str = "1.5cm"
    PDF_DPI: int = 300

    # Database settings
    # Default is for local development; override with DATABASE_URL env var in production
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", "postgresql://postgres:zoro@localhost:5432/vid2doc_dev"
    )
    DB_ECHO: bool = False

    # JWT Authentication settings
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY", "your-secret-key-here-change-in-production"
    )
    # Key used for encrypting sensitive data (API keys)
    # Defaults to SECRET_KEY for backward compatibility, but allows rotation of SECRET_KEY
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY") or SECRET_KEY
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # Refresh tokens valid for 7 days

    # Rate Limiting
    RATE_LIMIT_ANON: str = os.getenv("RATE_LIMIT_ANON", "10/minute")
    RATE_LIMIT_FREE: str = os.getenv("RATE_LIMIT_FREE", "10/minute")
    RATE_LIMIT_PRO: str = os.getenv("RATE_LIMIT_PRO", "100/minute")

    # Quota Limits (Monthly)
    QUOTA_LIMIT_FREE: int = int(os.getenv("QUOTA_LIMIT_FREE", "10"))
    QUOTA_LIMIT_PRO: int = int(os.getenv("QUOTA_LIMIT_PRO", "100"))

    # Security Settings
    # CORS allowed origins (comma-separated in env var)
    ALLOWED_ORIGINS: str = os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000",
    )

    # Maximum request body size in MB
    MAX_REQUEST_SIZE_MB: int = int(os.getenv("MAX_REQUEST_SIZE_MB", "10"))

    # Enable HSTS header (only for production with HTTPS)
    ENABLE_HSTS: bool = os.getenv("ENABLE_HSTS", "false").lower() == "true"

    # Email Configuration
    MAIL_USERNAME: str = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD: str = os.getenv("MAIL_PASSWORD", "")
    MAIL_FROM: str = os.getenv("MAIL_FROM", "noreply@vid2doc.com")
    MAIL_PORT: int = int(os.getenv("MAIL_PORT", "587"))
    MAIL_SERVER: str = os.getenv("MAIL_SERVER", "smtp-relay.brevo.com")
    MAIL_FROM_NAME: str = os.getenv("MAIL_FROM_NAME", "Vid2Doc")
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE) if ENV_FILE.exists() else None,
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def cors_origins(self) -> list[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create jobs directory if it doesn't exist
        self.JOBS_DIR.mkdir(exist_ok=True)


settings = Settings()

# Validate critical settings
if not settings.OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in environment variables")
