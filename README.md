# Flyer Generator

Flask app for creating `.docx` flyers from reusable Word templates. It includes
a browser form, a REST JSON API, Google OAuth 2.0 login, protected API
resources, and Redis-backed rate limiting.

## Project Structure

```text
main.py                    # Local entry point
passenger_wsgi.py          # Passenger WSGI adapter
flyergen/                  # Flask package
  api.py                   # REST JSON API
  oauth.py                 # Google OAuth 2.0 routes
  rate_limit.py            # Redis rate limiting
  routes.py                # Browser routes
  templates/               # HTML templates
  static/                  # CSS and JavaScript
assets/flyer_templates/    # Source DOCX flyer templates
data/generated_flyers/     # Runtime DOCX output
data/local_artifacts/      # Local diagnostics moved out of root
```



## Setup

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy `.env.example` values into your environment before using OAuth, Redis, or
email. At minimum, set:

```bash
APP_SECRET_KEY=replace-with-a-random-secret
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
REDIS_URL=redis://localhost:6379/0
```

In Google Cloud, create an OAuth client for a web application and add this
redirect URI:

```text
http://127.0.0.1:5000/auth/callback
```

Start Redis locally, then run the app:

```bash
python main.py
```

Open:

```text
http://127.0.0.1:5000
http://127.0.0.1:5000/api
```



## REST API

Public endpoints:

```bash
curl http://127.0.0.1:5000/api/v1/health
curl http://127.0.0.1:5000/api/v1/templates
curl http://127.0.0.1:5000/api/v1/flyers/available
```

`/api/v1/flyers/available` returns each flyer with a one-based `number`.

Protected endpoints require a Google OAuth session. In a browser, visit
`/auth/login`, finish Google login, then use the signed Flask `session` cookie
for curl:

```bash
curl -H "Cookie: session=<session-cookie>" \
  http://127.0.0.1:5000/api/v1/me
```

Create a flyer:

```bash
curl -X POST http://127.0.0.1:5000/api/v1/flyers \
  -H "Content-Type: application/json" \
  -H "Cookie: session=<session-cookie>" \
  -d '{
    "flyer_number": 1,
    "heading": "Summer Reading Kickoff",
    "month": "July",
    "day": "12",
    "year": "2026",
    "hour": "10",
    "minute": "00",
    "ampm": "AM",
    "end_hour": "12",
    "end_minute": "00",
    "end_ampm": "PM",
    "branch": "Main Library",
    "location": "Community Room",
    "description": "Stories, crafts, and signups for all ages.",
    "cta": "Register today",
    "contact_email": "library@example.com",
    "contact_phone": "555-0100"
  }'
```

The API still accepts `"template": "general-spring_flyer.docx"` for existing
clients, but new clients can use `flyer_number`.

Other protected resources:

```bash
curl -H "Cookie: session=<session-cookie>" \
  http://127.0.0.1:5000/api/v1/flyers/<flyer-id>

curl -L -H "Cookie: session=<session-cookie>" \
  -o flyer.docx \
  http://127.0.0.1:5000/api/v1/flyers/<flyer-id>/download

curl -X POST http://127.0.0.1:5000/api/v1/flyers/<flyer-id>/email \
  -H "Content-Type: application/json" \
  -H "Cookie: session=<session-cookie>" \
  -d '{"email": "recipient@example.com"}'
```

Protected API responses include Redis rate-limit headers:

```text
X-RateLimit-Limit
X-RateLimit-Remaining
X-RateLimit-Window-Seconds
```



## Checks

```bash
python -m compileall main.py flyergen
```



## References

[How to Write a Good README File for Your GitHub Project](https://www.freecodecamp.org/news/how-to-write-a-good-readme-file/) by freeCodeCamp.

[Commenting in Python](https://www.udacity.com/course/ai-programming-python-nanodegree--nd089) by Udacity.

[Artificial Intelligence and Career Empowerment](https://www.rhsmith.umd.edu/programs/executive-education/learning-opportunities-individuals/free-online-certificate-artificial-intelligence-and-career-empowerment) by the University of Maryland Robert H. Smith School of Business.

## License

MIT
