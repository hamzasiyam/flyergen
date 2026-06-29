"""Configuration values for the flyer generator application.

This module centralizes filesystem paths so route handlers and services can use
the same source of truth for templates, generated output, static files, and
Flask HTML templates.
"""

from pathlib import Path


class Config:
  """Class to store Flask configuration values used across the app.

  Args:
    None. This class is used as a configuration namespace and is not intended to
    be instantiated with custom arguments.

  Returns:
    None. The class exposes class attributes that Flask reads with
    `app.config.from_object`.
  """
  # Resolve the project root by moving from modules/config.py up to the repo.
  BASE_DIR = Path(__file__).resolve().parent.parent

  # Point Flask to the directory that contains JavaScript and CSS assets.
  STATIC_FOLDER = BASE_DIR / "static"

  # Point the flyer service to the Word document templates users can choose.
  TEMPLATE_FOLDER = BASE_DIR / "flyer_templates"

  # Point Flask to the directory containing Jinja HTML templates.
  FLASK_TEMPLATE_FOLDER = BASE_DIR / "templates"

  # Point the flyer service to the directory where generated files are saved.
  UPLOAD_FOLDER = BASE_DIR / "generated_flyers"
