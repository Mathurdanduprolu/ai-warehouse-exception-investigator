from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR.parent / ".env")
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    app_name: str = "AI Warehouse Exception Investigator"
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'warehouse_demo.db'}"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    agent_execution_mode: str = "mock"
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=(".env", str(BASE_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_mock_mode(self) -> bool:
        return self.agent_execution_mode.lower() == "mock"


@lru_cache
def get_settings() -> Settings:
    return Settings()

