"""Email delivery helpers for generated flyer download links.

This module reads SMTP settings from environment variables, builds the plain
text email body, and sends the message through an SMTP server.
"""

import os
import smtplib
from dataclasses import dataclass
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


class EmailConfigurationError(RuntimeError):
  """Class to represent missing or invalid email configuration.

  Args:
    message: A string explaining which SMTP setting is missing or invalid.

  Returns:
    None. This exception is raised and handled by the route layer.
  """
  pass


@dataclass(frozen=True)
class EmailSettings:
  """Class to store SMTP settings required to send email.

  Args:
    smtp_server: A string hostname for the SMTP server.
    smtp_port: An integer port number for the SMTP server.
    sender_email: A string email address used as the sender.
    sender_password: A string password or app password for SMTP login.

  Returns:
    None. Dataclass construction creates a settings object with the fields
    above.
  """
  smtp_server: str
  smtp_port: int
  sender_email: str
  sender_password: str

  @classmethod
  def from_env(cls):
    """Function to create email settings from environment variables.

    Args:
      cls: The EmailSettings class used to construct the returned object.

    Returns:
      EmailSettings: A validated settings object populated from environment
      variables.

    Raises:
      EmailConfigurationError: If a required environment variable is missing or
      if `SMTP_PORT` cannot be converted to an integer.
    """
    # Read the required SMTP environment variables into one dictionary.
    required_settings = {
      "SMTP_SERVER": os.environ.get("SMTP_SERVER"),
      "SMTP_PORT": os.environ.get("SMTP_PORT"),
      "SENDER_EMAIL": os.environ.get("SENDER_EMAIL"),
      "SENDER_PASSWORD": os.environ.get("SENDER_PASSWORD"),
    }

    # Identify any settings that are missing or blank.
    missing_settings = [
      name for name, value in required_settings.items() if not value
    ]

    # If any required settings are missing, stop before attempting SMTP login.
    if missing_settings:
      raise EmailConfigurationError(
        f"Missing email configuration: {', '.join(missing_settings)}")

    # Convert the SMTP port from an environment string to an integer.
    try:
      smtp_port = int(required_settings["SMTP_PORT"])

    # If the port is not numeric, raise a configuration error for the route.
    except ValueError as exc:
      raise EmailConfigurationError("SMTP_PORT must be a number.") from exc

    # Return a validated settings object that other functions can use.
    return cls(
      smtp_server=required_settings["SMTP_SERVER"],
      smtp_port=smtp_port,
      sender_email=required_settings["SENDER_EMAIL"],
      sender_password=required_settings["SENDER_PASSWORD"],
    )


def build_download_message(settings, recipient_email, download_link):
  """Function to build the email message containing a flyer download link.

  Args:
    settings: An EmailSettings object containing sender email information.
    recipient_email: A string email address for the person receiving the link.
    download_link: A string URL pointing to the generated flyer download route.

  Returns:
    MIMEMultipart: A MIME email message ready to be sent through SMTP.
  """
  # Create a multipart email container so headers and body can be attached.
  msg = MIMEMultipart()

  # Set the sender address from validated SMTP settings.
  msg["From"] = settings.sender_email

  # Set the recipient address from the submitted form field.
  msg["To"] = recipient_email

  # Set a short subject that explains what the email contains.
  msg["Subject"] = "Your Flyer Download Link"

  # Build the plain text body that includes the generated flyer download link.
  body = (
    "Hello,\n\n"
    "Your flyer is ready for download! Click the link below to access it:\n"
    f"{download_link}\n\n"
    "Best regards,\n"
    "Your Flyer App")

  # Attach the text body to the email message as plain text.
  msg.attach(MIMEText(body, "plain"))

  # Return the completed message to the sending function.
  return msg


def send_download_email(recipient_email, download_link):
  """Function to send a flyer download link email through SMTP.

  Args:
    recipient_email: A string email address for the intended recipient.
    download_link: A string URL pointing to the generated flyer download route.

  Returns:
    None. This function sends the email through SMTP and does not return a
    value.

  Raises:
    EmailConfigurationError: If SMTP settings are missing or invalid.
    smtplib.SMTPException: If the SMTP server rejects or fails the send request.
  """
  # Load SMTP settings from the environment before building the message.
  settings = EmailSettings.from_env()

  # Pass the settings, recipient, and link into the message builder.
  msg = build_download_message(settings, recipient_email, download_link)

  # Open an SMTP connection using the configured server and port.
  with smtplib.SMTP(settings.smtp_server, settings.smtp_port) as server:
    # Start TLS so credentials and email content are sent over an encrypted
    # connection when the SMTP server supports it.
    server.starttls()

    # Log in with the configured sender credentials.
    server.login(settings.sender_email, settings.sender_password)

    # Send the completed message from the sender to the recipient.
    server.sendmail(settings.sender_email, recipient_email, msg.as_string())
