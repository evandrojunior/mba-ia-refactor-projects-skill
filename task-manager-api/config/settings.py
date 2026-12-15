import os
import secrets

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class Settings:
    """Application configuration loaded from environment variables.

    All secrets are read from the environment. Safe development defaults are
    provided so the app boots without a .env file in local dev.
    """

    SECRET_KEY: str = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    # Lifetime (seconds) of issued auth tokens.
    TOKEN_TTL_SECONDS: int = int(os.environ.get("TOKEN_TTL_SECONDS", "3600"))
    DEBUG: bool = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    DB_PATH: str = os.environ.get("DB_PATH", "tasks.db")
    PORT: int = int(os.environ.get("PORT", "5000"))
    HOST: str = os.environ.get("HOST", "127.0.0.1")

    # SMTP (no hardcoded credentials)
    SMTP_HOST: str = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER: str = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD: str = os.environ.get("SMTP_PASSWORD", "")

    # Domain constants
    VALID_STATUSES = ["pending", "in_progress", "done", "cancelled"]
    VALID_ROLES = ["user", "admin", "manager"]
    MAX_TITLE_LENGTH = 200
    MIN_TITLE_LENGTH = 3
    MIN_PASSWORD_LENGTH = 4
    DEFAULT_PRIORITY = 3
    DEFAULT_COLOR = "#000000"
    HIGH_PRIORITY_THRESHOLD = 2
    RECENT_ACTIVITY_DAYS = 7


settings = Settings()
