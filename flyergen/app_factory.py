"""Flask application factory."""

from datetime import timedelta
from pathlib import Path

from flask import Flask

from .api import register_api_routes
from .config import Config
from .oauth import register_auth_routes
from .rate_limit import create_redis_client
from .routes import register_routes


def create_app(config_object=Config):
  """Build and configure the Flask application."""
  app = Flask(
    __name__,
    static_folder=str(config_object.STATIC_FOLDER),
    template_folder=str(config_object.FLASK_TEMPLATE_FOLDER),
  )
  app.config.from_object(config_object)
  app.permanent_session_lifetime = timedelta(hours=8)

  Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
  app.extensions["redis_client"] = create_redis_client(app.config["REDIS_URL"])

  register_auth_routes(app)
  register_api_routes(app)
  register_routes(app)

  return app
