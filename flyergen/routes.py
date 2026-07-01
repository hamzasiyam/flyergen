"""Browser route registration for the flyer generator."""

from flask import current_app, render_template, request, send_file, url_for

from .email_service import EmailConfigurationError, send_download_email
from .flyer_service import find_generated_flyer, generate_flyer
from .template_catalog import list_flyer_templates


def register_routes(app):
  """Register HTML form and download routes."""

  @app.route("/", methods=["GET", "POST"])
  def index():
    """Render the form or generate a flyer from submitted data."""
    if request.method == "POST":
      try:
        flyer = generate_flyer(
          request.form,
          current_app.config["TEMPLATE_FOLDER"],
          current_app.config["UPLOAD_FOLDER"],
        )
      except (FileNotFoundError, ValueError) as exc:
        current_app.logger.warning("Flyer generation failed: %s", exc)
        return str(exc), 400

      download_link = url_for(
        "download", unique_id=flyer.unique_id, _external=True)
      return render_template(
        "success.html",
        unique_id=flyer.unique_id,
        download_link=download_link,
      )

    return render_template(
      "index.html",
      templates=list_flyer_templates(current_app.config["TEMPLATE_FOLDER"]),
    )

  @app.route("/download/<unique_id>")
  def download(unique_id):
    """Send a generated flyer file to the browser."""
    file_path = find_generated_flyer(
      unique_id, current_app.config["UPLOAD_FOLDER"])

    if file_path is None:
      return "File not found", 404

    return send_file(file_path, as_attachment=True)

  @app.route("/send_email", methods=["POST"])
  def send_email():
    """Email a generated flyer download link."""
    download_link = request.form["download_link"]
    recipient_email = request.form["email"]

    try:
      send_download_email(recipient_email, download_link)
    except EmailConfigurationError as exc:
      current_app.logger.warning("Email configuration failed: %s", exc)
      return "Error: Email could not be sent.", 500
    except Exception:
      current_app.logger.exception("Email delivery failed.")
      return "Error: Email could not be sent.", 500

    return "Email sent successfully!"
