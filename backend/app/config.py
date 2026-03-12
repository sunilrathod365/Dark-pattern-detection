"""Configuration management for the Dark Pattern Detection backend."""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # ── Server ────────────────────────────────────────────────────────────────
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # ── CORS ──────────────────────────────────────────────────────────────────
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # ── Model Paths ───────────────────────────────────────────────────────────
    YOLO_MODEL_PATH: str = "models/yolov8n.pt"
    NLP_MODEL_NAME: str = "bert-base-uncased"

    # ── Google Gemini / Generative AI ─────────────────────────────────────────
    GOOGLE_API_KEY: str = ""

    # ── Analysis Tuning ───────────────────────────────────────────────────────
    # Lower = detect more patterns (trade-off: more false positives)
    CONFIDENCE_THRESHOLD: float = 0.25
    MAX_IMAGE_SIZE: int = 10_485_760  # 10 MB
    ALLOWED_EXTENSIONS: str = "jpg,jpeg,png,webp,bmp,gif"

    # ── Scraping ──────────────────────────────────────────────────────────────
    BROWSER_HEADLESS: bool = True
    SCREENSHOT_TIMEOUT: int = 30_000
    PAGE_LOAD_TIMEOUT: int = 30_000

    # ── OCR ───────────────────────────────────────────────────────────────────
    OCR_LANGUAGES: str = "en"
    OCR_GPU: bool = False

    # ── Caching ───────────────────────────────────────────────────────────────
    # Keep False for development so every upload triggers a fresh analysis
    ENABLE_RESULT_CACHE: bool = False

    # ── Derived helpers ───────────────────────────────────────────────────────

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @property
    def allowed_extensions_list(self) -> List[str]:
        return [e.strip().lower() for e in self.ALLOWED_EXTENSIONS.split(",")]

    @property
    def ocr_languages_list(self) -> List[str]:
        return [l.strip() for l in self.OCR_LANGUAGES.split(",")]

    @property
    def gemini_enabled(self) -> bool:
        return bool(self.GOOGLE_API_KEY and self.GOOGLE_API_KEY.strip())

    class Config:
        env_file = ".env"
        case_sensitive = True


# Singleton settings instance
settings = Settings()
