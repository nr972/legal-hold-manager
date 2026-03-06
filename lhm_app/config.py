from enum import Enum
from pathlib import Path

from pydantic_settings import BaseSettings


class EmailMode(str, Enum):
    SMTP = "smtp"
    SIMULATION = "simulation"


class Settings(BaseSettings):
    # Application
    app_name: str = "Legal Hold Manager"
    debug: bool = False

    # Database
    database_url: str = "sqlite:///./data/legal_hold.db"

    # Authentication
    secret_key: str = "change-me-in-production-use-a-real-secret-key"
    access_token_expire_minutes: int = 1440  # 24 hours
    algorithm: str = "HS256"

    # Email
    email_mode: EmailMode = EmailMode.SIMULATION
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "legalholds@example.com"
    smtp_use_tls: bool = True

    # Frontend
    api_base_url: str = "http://localhost:8000"
    frontend_port: int = 8501

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


settings = Settings()

# Ensure data directory exists
DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)
