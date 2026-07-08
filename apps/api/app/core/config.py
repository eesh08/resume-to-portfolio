from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Resume Portfolio API"
    api_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:3000"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60 * 24
    database_url: str = Field(default=f"sqlite:///{BASE_DIR / 'app.db'}")
    upload_dir: str = str(BASE_DIR / "uploads")


settings = Settings()
