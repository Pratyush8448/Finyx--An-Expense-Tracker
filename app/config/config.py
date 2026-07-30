import os
from datetime import timedelta

from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


class Config:
    """Base configuration class."""

    # ------------------------------------------------------------------
    # Flask
    # ------------------------------------------------------------------
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        os.urandom(32).hex()
    )

    # ------------------------------------------------------------------
    # Database
    # ------------------------------------------------------------------
    database_url = os.getenv(
    "DATABASE_URL",
    "sqlite:///expense_tracker.db"
)

    if database_url.startswith("postgres://"):
        database_url = database_url.replace(
            "postgres://",
            "postgresql://",
            1
        )

    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ------------------------------------------------------------------
    # Session Configuration
    # ------------------------------------------------------------------
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    SESSION_COOKIE_SECURE = os.getenv(
        "FLASK_ENV"
    ) == "production"

    REMEMBER_COOKIE_SECURE = os.getenv(
        "FLASK_ENV"
    ) == "production"
    # ------------------------------------------------------------------
    # File Upload Configuration
    # ------------------------------------------------------------------
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB

    PROFILE_UPLOAD_FOLDER = "app/static/uploads/profiles"
    RECEIPT_UPLOAD_FOLDER = "app/static/uploads/receipts"

    ALLOWED_IMAGE_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "webp"
    }

    ALLOWED_RECEIPT_EXTENSIONS = {
        "png",
        "jpg",
        "jpeg",
        "pdf"
    }

    # ------------------------------------------------------------------
    # Flask-Mail
    # ------------------------------------------------------------------
    MAIL_SERVER = os.getenv("MAIL_SERVER")
    MAIL_PORT = int(os.getenv("MAIL_PORT", 587))
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_DEFAULT_SENDER")

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------
    WTF_CSRF_TIME_LIMIT = None

    # ------------------------------------------------------------------
    # Pagination
    # ------------------------------------------------------------------
    EXPENSES_PER_PAGE = 10

    # ------------------------------------------------------------------
    # Default Currency
    # ------------------------------------------------------------------
    DEFAULT_CURRENCY = "INR"


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False

    SESSION_COOKIE_SECURE = True
    REMEMBER_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig
}