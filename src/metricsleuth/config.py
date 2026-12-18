from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    SYNTHETIC_DB_PATH: str = str(PROJECT_ROOT / "data" / "synthetic_db.db")
