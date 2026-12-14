import os
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).resolve().parent.parent.parent
APP_DIR = BASE_DIR / "app"
TEMP_UPLOAD_DIR = BASE_DIR / "tmp_uploads"
MODEL_ARTIFACTS_DIR = BASE_DIR / "ml" / "artifacts"
REPORTS_TEMP_DIR = BASE_DIR / "tmp_reports"

TEMP_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
MODEL_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_TEMP_DIR.mkdir(parents=True, exist_ok=True)


class Settings:
    PROJECT_NAME: str = "SmartTailor 360 API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    # Database: SQLite by default, PostgreSQL-ready via DATABASE_URL env var
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'smarttailor360.db'}")

    # Security & Upload constraints
    MAX_UPLOAD_SIZE_BYTES: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10")) * 1024 * 1024
    ALLOWED_EXTENSIONS: set[str] = {".jpg", ".jpeg", ".png", ".webp"}
    ALLOWED_MIME_TYPES: set[str] = {"image/jpeg", "image/png", "image/webp"}

    # CORS
    CORS_ORIGINS: List[str] = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    ).split(",")

    # ML Model path
    TRAINED_MODEL_PATH: Path = MODEL_ARTIFACTS_DIR / "measurement_regressor.joblib"

    # Privacy: auto-purge raw uploaded images after analysis unless user explicitly opts in
    AUTO_DELETE_RAW_IMAGES: bool = os.getenv("AUTO_DELETE_RAW_IMAGES", "true").lower() == "true"


settings = Settings()
