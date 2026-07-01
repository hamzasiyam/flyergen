"""Application entry point for local runs and WSGI imports."""

from flyergen.app_factory import create_app


app = create_app()


def run():
  """Start the Flask development server."""
  app.run(host="0.0.0.0", port=5000)


if __name__ == "__main__":
  run()
