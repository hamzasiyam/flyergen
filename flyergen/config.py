"""Application configuration."""

import os
from pathlib import Path


class Config:
  """Configuration namespace loaded by Flask."""

  BASE_DIR = Path(__file__).resolve().parent.parent
  PACKAGE_DIR = Path(__file__).resolve().parent

  STATIC_FOLDER = PACKAGE_DIR / "static"
  FLASK_TEMPLATE_FOLDER = PACKAGE_DIR / "templates"
  TEMPLATE_FOLDER = BASE_DIR / "assets" / "flyer_templates"
  UPLOAD_FOLDER = BASE_DIR / "data" / "generated_flyers"

  SECRET_KEY = os.environ.get("APP_SECRET_KEY", "dev-change-me")
  SESSION_COOKIE_HTTPONLY = True
  SESSION_COOKIE_SAMESITE = "Lax"

  GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
  GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET")

  REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
  API_RATE_LIMIT_MAX = int(os.environ.get("API_RATE_LIMIT_MAX", "60"))
  API_RATE_LIMIT_WINDOW_SECONDS = int(
    os.environ.get("API_RATE_LIMIT_WINDOW_SECONDS", "60"))
