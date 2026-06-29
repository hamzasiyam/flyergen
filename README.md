# Flyer Generator

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-2.x-black)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-smoke%20checks-yellow)
![Status](https://img.shields.io/badge/status-active-brightgreen)

Flyer Generator is a Flask web application for creating customized `.docx`
flyers from reusable Microsoft Word templates.

## Project Description

Flyer Generator provides a browser-based form where users enter event details,
choose a flyer template, and generate a downloadable Word document. The app
renders submitted form values into templates stored in `flyer_templates/`, saves
the generated files in `generated_flyers/`, and exposes a unique download link
for each generated flyer.

The project is organized as a modular Flask application. `main.py` is the single
entry point, while the `modules/` package separates application setup, routing,
configuration, flyer generation, and email delivery. Flask is used for HTTP
routing, HTML template rendering, static file serving, form handling, and file
download responses. `docxtpl` handles the Word document templating layer.

## Table of Contents

- [Project Description](#project-description)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Tests](#tests)
- [Contributing](#contributing)
- [License](#license)
- [References](#references)

## Features

- Multi-step web form for collecting flyer content.
- Template selection from existing `.docx` flyer designs.
- Dynamic Word document generation with `docxtpl`.
- Unique generated file names using UUIDs.
- Download route for generated flyers.
- Optional email delivery of flyer download links through SMTP.
- Modular application structure with a single executable entry point.

## Project Structure

```text
main.py                  # Single entry point for local runs and WSGI imports
passenger_wsgi.py        # Deployment adapter that exposes main.app
modules/
  __init__.py
  app_factory.py         # Builds and configures the Flask application
  config.py              # Shared filesystem paths and app configuration
  routes.py              # Flask routes and request/response flow
  flyer_service.py       # DOCX rendering and generated-file lookup
  email_service.py       # SMTP configuration and email delivery
templates/
  index.html             # Flyer creation form
  success.html           # Download and email confirmation page
static/
  script.js              # Multi-step form behavior
  style.css              # App styling
flyer_templates/         # Source DOCX templates
generated_flyers/        # Generated DOCX output files
requirements.txt         # Runtime dependency list
pyproject.toml           # Poetry project metadata
```

## Installation

### Requirements

- Python 3.10
- pip
- A modern browser
- Optional: SMTP credentials for sending download links by email

Runtime dependencies are listed in `requirements.txt`:

- Flask
- docxtpl
- Werkzeug
- python-docx
- Jinja2

### Setup

1. Clone the repository and move into the project directory:

```bash
git clone <repository-url>
cd flyergen
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the virtual environment:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Start the Flask development server from the project root:

```bash
python main.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

Then complete the form, choose a flyer template, submit it, and download the
generated flyer from the success page.

## Configuration

The email feature uses SMTP environment variables. Set these before running the
app if you want users to email generated flyer download links:

```bash
# Windows PowerShell
$env:SMTP_SERVER = "smtp.example.com"
$env:SMTP_PORT = "587"
$env:SENDER_EMAIL = "you@example.com"
$env:SENDER_PASSWORD = "your-password"

# macOS/Linux
export SMTP_SERVER="smtp.example.com"
export SMTP_PORT="587"
export SENDER_EMAIL="you@example.com"
export SENDER_PASSWORD="your-password"
```

Generated flyers are written to `generated_flyers/`. Source templates are read
from `flyer_templates/`.

## Tests

There is not currently a committed automated test suite in this repository.
Until a `tests/` directory is added, use this smoke check to verify that the
Python modules compile:

```bash
python -m compileall main.py modules
```

When tests are added, the recommended standard-library command is:

```bash
python -m unittest discover -s tests
```

If the project later adopts `pytest`, run:

```bash
pytest
```

## Contributing

Contributions are welcome. To contribute:

1. Fork the repository.
2. Create a feature branch:

```bash
git checkout -b feature/your-change
```

3. Make focused changes that match the existing modular structure.
4. Add or update tests when behavior changes.
5. Run the available checks before opening a pull request.
6. Open a pull request with a clear summary of the change and any testing notes.

Please avoid committing generated flyers, local virtual environments, secrets,
or machine-specific files.

## License

This project is licensed under the MIT License.

## References

"This README was structured based on the principles outlined in How to Write a Good README File for Your GitHub Project (https://www.freecodecamp.org/news/how-to-write-a-good-readme-file/) by freeCodeCamp."

"Code comments were written using principles from AI Programming with Python - Module Name: Commenting in Python (https://www.udacity.com/course/ai-programming-python-nanodegree--nd089) by Udacity."
