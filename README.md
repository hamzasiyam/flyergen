# Flyer Generator

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-2.x-black)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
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

Folders such as `venv/`, `.cache/`, `__pycache__/`, `tmp/`, and
`generated_flyers/` are local or runtime artifacts. They are intentionally
ignored by `.gitignore` so the repository stays focused on source code,
templates, static assets, and documentation.

## Program Flow

```mermaid
flowchart TD
  A["User opens the Flyer Generator app"] --> B["Flask handles GET /"]
  B --> C["Render templates/index.html"]
  C --> D["User completes the multi-step form"]
  D --> E["User submits POST / with flyer details"]
  E --> F["routes.index reads request.form"]
  F --> G["flyer_service.generate_flyer validates selected template"]
  G --> H{"Template exists?"}
  H -- "No" --> I["Return HTTP 400 with template error"]
  H -- "Yes" --> J["docxtpl renders the selected .docx template"]
  J --> K["Save generated flyer in generated_flyers/ with UUID filename"]
  K --> L["Render templates/success.html with download link"]
  L --> M{"User action"}
  M -- "Download flyer" --> N["Flask handles GET /download/<unique_id>"]
  N --> O["flyer_service.find_generated_flyer locates saved file"]
  O --> P{"File exists?"}
  P -- "No" --> Q["Return HTTP 404 File not found"]
  P -- "Yes" --> R["send_file returns the flyer as an attachment"]
  M -- "Email link" --> S["Flask handles POST /send_email"]
  S --> T["email_service reads SMTP environment variables"]
  T --> U{"SMTP configured?"}
  U -- "No" --> V["Return HTTP 500 generic email error"]
  U -- "Yes" --> W["Build and send email with download link"]
  W --> X["Return email sent confirmation"]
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
Until a `tests/` directory is added, use this syntax check to verify that the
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

## Statement of AI Use

I use generative AI to accelerate my coding, but strictly maintain a "human in
the loop" to ensure accountability and accuracy. Because AI is not a substitute
for foundational programming knowledge and can produce confident errors
(hallucinations), I actively apply my expertise to debug and refine all
automated suggestions.

I am also highly vigilant against AI bias, recognizing that machine learning
models can easily absorb and amplify historical inequalities. To build fair
applications, I critically evaluate my algorithms and avoid flawed proxies—
*using an easily measurable but misleading metric to represent a complex
reality, much like using a person's zip code to judge their financial
reliability*. By recognizing these limitations, I ensure incomplete data does
not unfairly penalize vulnerable groups. Ultimately, the responsibility for the
code rests entirely with me.

## License

This project is licensed under the MIT License.

## References

"This README was structured based on the principles outlined in How to Write a Good README File for Your GitHub Project (https://www.freecodecamp.org/news/how-to-write-a-good-readme-file/) by freeCodeCamp."

"Code comments were written using principles from AI Programming with Python - Module Name: Commenting in Python (https://www.udacity.com/course/ai-programming-python-nanodegree--nd089) by Udacity."

"The Statement of AI Use was informed by the University of Maryland Robert H. Smith School of Business resource on artificial intelligence and career empowerment (https://www.rhsmith.umd.edu/programs/executive-education/learning-opportunities-individuals/free-online-certificate-artificial-intelligence-and-career-empowerment)."
