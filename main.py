"""Application entry point for running the flyer generator web app.

This module creates the Flask application once and exposes it as `app` so both
local development and WSGI deployment tools can import the same object.
"""

from modules.app_factory import create_app


# Create the Flask application by calling the shared app factory.
app = create_app()


def run():
  """Function to start the Flask development server.

  Args:
    None.

  Returns:
    None. This function starts Flask's blocking development server and does not
    return a value while the server is running.
  """
  # Start the web server on all network interfaces so local and hosted
  # environments can reach the app on port 5000.
  app.run(host="0.0.0.0", port=5000)


# If this file is executed directly with `python main.py`, run the server.
if __name__ == "__main__":
  # Call the local server runner defined above.
  run()
