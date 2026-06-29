"""HTTP route registration for the flyer generator application.

This module connects browser requests to the flyer generation and email service
functions while keeping Flask-specific code out of the service modules.
"""

from flask import current_app, render_template, request, send_file, url_for

from .email_service import EmailConfigurationError, send_download_email
from .flyer_service import find_generated_flyer, generate_flyer


def register_routes(app):
  """Function to register all Flask routes on an application instance.

  Args:
    app: A Flask application object that should receive the URL route handlers.

  Returns:
    None. This function registers routes on the provided app and does not return
    a value.
  """

  @app.route("/", methods=["GET", "POST"])
  def index():
    """Function to render the form or generate a flyer from submitted data.

    Args:
      None. Flask provides request data through the global `request` object.

    Returns:
      str | tuple | flask.Response: For GET requests, rendered HTML for the
      form page. For valid POST requests, rendered HTML for the success page.
      For invalid POST requests, a plain text error message with HTTP 400.
    """
    # If the browser submitted the form, generate a flyer from request data.
    if request.method == "POST":
      # Try to render a DOCX file using the submitted form and app config paths.
      try:
        flyer = generate_flyer(
          request.form,
          current_app.config["TEMPLATE_FOLDER"],
          current_app.config["UPLOAD_FOLDER"],
        )

      # If the selected template is missing or invalid, return a client error.
      except (FileNotFoundError, ValueError) as exc:
        # Log the reason so maintainers can debug bad submissions.
        current_app.logger.warning("Flyer generation failed: %s", exc)

        # Return the error text and a 400 status to the browser.
        return str(exc), 400

      # Build an absolute download URL that can be shown and emailed.
      download_link = url_for(
        "download", unique_id=flyer.unique_id, _external=True)

      # Render the success page with the UUID and full download link.
      return render_template(
        "success.html",
        unique_id=flyer.unique_id,
        download_link=download_link,
      )

    # If the request is not a form submission, show the blank form page.
    return render_template("index.html")

  @app.route("/download/<unique_id>")
  def download(unique_id):
    """Function to send a generated flyer file to the browser.

    Args:
      unique_id: A string UUID captured from the download URL.

    Returns:
      flask.Response | tuple: A file download response when the flyer exists, or
      a plain text "File not found" response with HTTP 404.
    """
    # Look up a generated file whose filename begins with this UUID.
    file_path = find_generated_flyer(
      unique_id, current_app.config["UPLOAD_FOLDER"])

    # If no file was found for the UUID, tell the browser it does not exist.
    if file_path is None:
      return "File not found", 404

    # If the file exists, send it as an attachment for download.
    return send_file(file_path, as_attachment=True)

  @app.route("/send_email", methods=["POST"])
  def send_email():
    """Function to email a generated flyer download link to a recipient.

    Args:
      None. Flask provides form fields through the global `request` object.

    Returns:
      str | tuple: A success message when SMTP delivery succeeds, or an error
      message with HTTP 500 when configuration or delivery fails.
    """
    # Read the generated flyer download URL from the hidden form field.
    download_link = request.form["download_link"]

    # Read the recipient email address entered by the user.
    recipient_email = request.form["email"]

    # Try to send the email using the SMTP helper module.
    try:
      send_download_email(recipient_email, download_link)

    # If SMTP settings are missing or invalid, log a configuration warning.
    except EmailConfigurationError as exc:
      current_app.logger.warning("Email configuration failed: %s", exc)

      # Return a generic message so sensitive configuration details stay hidden.
      return "Error: Email could not be sent.", 500

    # If any other delivery error occurs, log the stack trace for debugging.
    except Exception:
      current_app.logger.exception("Email delivery failed.")

      # Return a generic error message to the browser.
      return "Error: Email could not be sent.", 500

    # If SMTP delivery completed without an exception, report success.
    return "Email sent successfully!"
