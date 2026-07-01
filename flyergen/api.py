"""REST JSON API routes."""

from flask import current_app, jsonify, render_template, request, send_file, url_for

from .email_service import EmailConfigurationError, send_download_email
from .flyer_service import find_generated_flyer, generate_flyer
from .oauth import current_user, login_required
from .rate_limit import rate_limited
from .template_catalog import list_flyer_templates, resolve_template_selection

FLYER_FIELDS = [
  "heading",
  "month",
  "day",
  "year",
  "hour",
  "minute",
  "ampm",
  "end_hour",
  "end_minute",
  "end_ampm",
  "branch",
  "location",
  "description",
  "cta",
  "contact_email",
  "contact_phone",
]


def _json_error(error, message, status_code):
  response = jsonify({"error": error, "message": message})
  response.status_code = status_code
  return response


def _flyer_payload(payload, template_folder):
  data = {field: str(payload.get(field, "")) for field in FLYER_FIELDS}
  selection = payload.get(
    "flyer_number",
    payload.get("template_number", payload.get("template", "")),
  )
  data["template"] = resolve_template_selection(selection, template_folder)
  return data


def register_api_routes(app):
  """Register JSON API and browser API console routes."""

  @app.get("/api")
  def api_console():
    return render_template("api_console.html")

  @app.get("/api/v1/health")
  def api_health():
    return jsonify({
      "status": "ok",
      "service": "flyer-generator",
      "version": "v1",
    })

  @app.get("/api/v1/templates")
  def api_templates():
    return jsonify({
      "templates": list_flyer_templates(current_app.config["TEMPLATE_FOLDER"])
    })

  @app.get("/api/v1/flyers/available")
  def api_available_flyers():
    templates = list_flyer_templates(current_app.config["TEMPLATE_FOLDER"])
    return jsonify({
      "flyers": [
        {
          "number": template["number"],
          "name": template["name"],
          "template": template["id"],
        }
        for template in templates
      ]
    })

  @app.get("/api/v1/me")
  @login_required
  @rate_limited()
  def api_me():
    return jsonify({"user": current_user()})

  @app.post("/api/v1/flyers")
  @login_required
  @rate_limited()
  def api_create_flyer():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
      return _json_error(
        "invalid_json", "Send a JSON object in the request body.", 400)

    try:
      flyer = generate_flyer(
        _flyer_payload(payload, current_app.config["TEMPLATE_FOLDER"]),
        current_app.config["TEMPLATE_FOLDER"],
        current_app.config["UPLOAD_FOLDER"],
      )
    except (FileNotFoundError, ValueError) as exc:
      return _json_error("invalid_flyer_request", str(exc), 400)

    response = jsonify({
      "id": flyer.unique_id,
      "template": flyer.template_name,
      "filename": flyer.file_path.name,
      "download_url": url_for(
        "api_download_flyer",
        unique_id=flyer.unique_id,
        _external=True,
      ),
      "links": {
        "self": url_for(
          "api_get_flyer", unique_id=flyer.unique_id, _external=True),
        "download": url_for(
          "api_download_flyer",
          unique_id=flyer.unique_id,
          _external=True,
        ),
      },
    })
    response.status_code = 201
    return response

  @app.get("/api/v1/flyers/<unique_id>")
  @login_required
  @rate_limited()
  def api_get_flyer(unique_id):
    file_path = find_generated_flyer(
      unique_id, current_app.config["UPLOAD_FOLDER"])

    if file_path is None:
      return _json_error("not_found", "Flyer was not found.", 404)

    return jsonify({
      "id": unique_id,
      "filename": file_path.name,
      "size_bytes": file_path.stat().st_size,
      "download_url": url_for(
        "api_download_flyer", unique_id=unique_id, _external=True),
    })

  @app.get("/api/v1/flyers/<unique_id>/download")
  @login_required
  @rate_limited()
  def api_download_flyer(unique_id):
    file_path = find_generated_flyer(
      unique_id, current_app.config["UPLOAD_FOLDER"])

    if file_path is None:
      return _json_error("not_found", "Flyer was not found.", 404)

    return send_file(file_path, as_attachment=True)

  @app.post("/api/v1/flyers/<unique_id>/email")
  @login_required
  @rate_limited()
  def api_email_flyer(unique_id):
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or not payload.get("email"):
      return _json_error(
        "invalid_json", "Send JSON with an email property.", 400)

    file_path = find_generated_flyer(
      unique_id, current_app.config["UPLOAD_FOLDER"])
    if file_path is None:
      return _json_error("not_found", "Flyer was not found.", 404)

    download_link = url_for(
      "api_download_flyer", unique_id=unique_id, _external=True)

    try:
      send_download_email(str(payload["email"]), download_link)
    except EmailConfigurationError as exc:
      current_app.logger.warning("Email configuration failed: %s", exc)
      return _json_error(
        "email_not_configured", "SMTP settings are missing or invalid.", 503)
    except Exception:
      current_app.logger.exception("Email delivery failed.")
      return _json_error("email_failed", "Email could not be sent.", 502)

    return jsonify({"status": "sent", "email": str(payload["email"])})
