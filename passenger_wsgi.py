"""WSGI adapter for hosting providers that load `application`.

This module imports the already-created Flask app from `main.py` and exposes it
under the conventional `application` name expected by Passenger-style servers.
"""

# Import the Flask app object and alias it to the WSGI variable name.
from main import app as application
