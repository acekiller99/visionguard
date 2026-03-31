from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # App
    APP_NAME: str = "VisionGuard"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production"  # overridden via env

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://visionguard:visionguard@localhost:5432/visionguard"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Auth / JWT
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    JWT_ALGORITHM: str = "HS256"

    # Storage
    STORAGE_PATH: str = "./storage"
    SNAPSHOT_PATH: str = "./storage/snapshots"
    CLIP_PATH: str = "./storage/clips"
    HEATMAP_PATH: str = "./storage/heatmaps"
    RECORDING_PATH: str = "./storage/recordings"

    # AI / Detection
    DEFAULT_MODEL: str = "yolo-nas-s"
    DEFAULT_CONFIDENCE_THRESHOLD: float = 0.5
    DEFAULT_PROCESS_FPS: int = 10

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "case_sensitive": True}


@lru_cache
def get_settings() -> Settings:
    return Settings()
