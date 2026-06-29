"""Flask application factory for the flyer generator.

This module owns application construction so tests, local runs, and WSGI
servers can all create the app through one consistent path.
"""

from pathlib import Path

from flask import Flask

from .config import Config
from .routes import register_routes


def create_app(config_object=Config):
  """Function to build and configure the Flask application.

  Args:
    config_object: A class or object containing Flask configuration attributes.
      By default this should be `modules.config.Config`.

  Returns:
    Flask: A configured Flask application with routes registered and the output
    directory created.
  """
  # Create the Flask app and explicitly connect it to this project's static and
  # template folders.
  app = Flask(
    __name__,
    static_folder=str(config_object.STATIC_FOLDER),
    template_folder=str(config_object.FLASK_TEMPLATE_FOLDER),
  )

  # Load all uppercase configuration attributes from the provided config object.
  app.config.from_object(config_object)

  # Ensure generated_flyers exists before a request tries to save a DOCX file.
  Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

  # Pass the app into the route module so each URL endpoint is registered.
  register_routes(app)

  # Return the fully configured app to the caller, usually main.py or WSGI.
  return app
