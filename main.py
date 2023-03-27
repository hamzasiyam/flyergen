from flask import Flask, render_template, request, send_file, url_for

from docxtpl import DocxTemplate

import os

from werkzeug.utils import secure_filename

from uuid import uuid4

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

app = Flask(__name__)

app.config['UPLOAD_FOLDER'] = 'generated_flyers'

app.config['TEMPLATE_FOLDER'] = 'flyer_templates'

# Create the generated_flyers directory if it doesn't exist

if not os.path.exists(app.config['UPLOAD_FOLDER']):

  os.makedirs(app.config['UPLOAD_FOLDER'])


@app.route('/', methods=['GET', 'POST'])
def index():

  if request.method == 'POST':

    # Retrieve form data

    form_data = {field: request.form[field] for field in request.form}

    # Get the selected template

    selected_template = form_data.pop('template')

    # Create a dictionary containing the form data

    context = form_data

    # Create an instance of the DocxTemplate class with the filename of the selected Word template document

    doc = DocxTemplate(
      os.path.join(app.config['TEMPLATE_FOLDER'], selected_template))

    # Use the context dictionary to render the variables in the template document

    doc.render(context)

    # Generate a unique ID for the flyer

    unique_id = str(uuid4())

    # Save the rendered document with the unique ID as part of the filename

    generated_filename = f"{unique_id}-{selected_template}"

    doc.save(os.path.join(app.config['UPLOAD_FOLDER'], generated_filename))

    # Pass the unique ID to the success template

    download_link = url_for('download', unique_id=unique_id, _external=True)

    return render_template('success.html',
                           unique_id=unique_id,
                           download_link=download_link)

  return render_template('index.html')


@app.route('/download/<unique_id>')
def download(unique_id):

  # Get a list of all generated files that start with the unique_id

  matching_files = [
    f for f in os.listdir(app.config['UPLOAD_FOLDER'])
    if f.startswith(unique_id)
  ]

  if not matching_files:

    return "File not found", 404

  # Ensure the filename is secure and doesn't contain any invalid characters

  filename = secure_filename(matching_files[0])

  # Return the generated flyer using the unique ID

  return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename),
                   as_attachment=True)


@app.route('/send_email', methods=['POST'])
def send_email():
  download_link = request.form['download_link']
  recipient_email = request.form['email']

  # Set up your email configurations
  # Replace these with your own email account and settings
  smtp_server = os.environ.get('SMTP_SERVER')
  smtp_port = os.environ.get('SMTP_PORT')
  sender_email = os.environ.get('SENDER_EMAIL')
  sender_password = os.environ.get('SENDER_PASSWORD')

  # Create email
  msg = MIMEMultipart()
  msg['From'] = sender_email
  msg['To'] = recipient_email
  msg['Subject'] = "Your Flyer Download Link"

  body = f"Hello,\n\nYour flyer is ready for download! Click the link below to access it:\n{download_link}\n\nBest regards,\nYour Flyer App"
  msg.attach(MIMEText(body, 'plain'))

  # Send email
  try:
    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, recipient_email, msg.as_string())
    server.quit()

    return "Email sent successfully!"
  except Exception as e:
    print(e)
    return "Error: Email could not be sent."


if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)
