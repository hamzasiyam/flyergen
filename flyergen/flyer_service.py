"""Flyer document generation helpers.

This module contains the non-HTTP logic for rendering Word templates and
finding generated flyer files on disk.
"""

from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from docxtpl import DocxTemplate
from werkzeug.utils import secure_filename


@dataclass(frozen=True)
class GeneratedFlyer:
  """Class to describe a successfully generated flyer file.

  Args:
    unique_id: A string UUID used to identify the generated flyer in URLs.
    template_name: A string filename for the source `.docx` template.
    file_path: A pathlib.Path pointing to the generated `.docx` output file.

  Returns:
    None. Dataclass construction creates a data object with the fields above.
  """
  unique_id: str
  template_name: str
  file_path: Path


def generate_flyer(form_data, template_folder, output_folder):
  """Function to create a customized flyer document from submitted form data.

  Args:
    form_data: A mapping-like object, usually Flask's `request.form`, containing
      a `template` field plus template variables such as heading, date, and
      location. Keys and values should be strings.
    template_folder: A string or pathlib.Path pointing to the directory that
      stores source `.docx` flyer templates.
    output_folder: A string or pathlib.Path pointing to the directory where the
      generated `.docx` file should be saved.

  Returns:
    GeneratedFlyer: A data object containing the UUID, source template name, and
    generated file path.

  Raises:
    ValueError: If no template name is present in the submitted form data.
    FileNotFoundError: If the selected template file does not exist.
  """
  # Copy the incoming form data into a normal dictionary so this function can
  # safely remove the template field without mutating Flask's request object.
  data = dict(form_data)

  # Pull out the selected template and sanitize it before using it as a filename.
  selected_template = secure_filename(data.pop("template", ""))

  # If no template was selected, stop before trying to render a document.
  if not selected_template:
    raise ValueError("A flyer template must be selected.")

  # Build the full path to the selected template inside the template directory.
  template_path = Path(template_folder) / selected_template

  # If the requested template is missing, stop with an explicit file error.
  if not template_path.is_file():
    raise FileNotFoundError(f"Template not found: {selected_template}")

  # Convert the output folder to a Path so directory and file operations are
  # consistent across operating systems.
  output_path = Path(output_folder)

  # Create the output directory if it does not already exist.
  output_path.mkdir(parents=True, exist_ok=True)

  # Load the Word template so docxtpl can replace placeholder variables.
  doc = DocxTemplate(str(template_path))

  # Render the template with submitted form values such as heading and location.
  doc.render(data)

  # Generate a unique ID so each flyer has a stable download identifier.
  unique_id = str(uuid4())

  # Combine the UUID and template name to make the saved filename traceable.
  generated_filename = f"{unique_id}-{selected_template}"

  # Build the full output file path for the generated flyer.
  generated_file_path = output_path / generated_filename

  # Save the rendered Word document to disk.
  doc.save(str(generated_file_path))

  # Return metadata the route layer needs to build a download URL.
  return GeneratedFlyer(
    unique_id=unique_id,
    template_name=selected_template,
    file_path=generated_file_path,
  )


def find_generated_flyer(unique_id, output_folder):
  """Function to find a generated flyer by its unique download ID.

  Args:
    unique_id: A string UUID from the download URL path.
    output_folder: A string or pathlib.Path pointing to the generated flyer
      directory.

  Returns:
    pathlib.Path | None: The first matching generated flyer path if one exists;
    otherwise None.
  """
  # Sanitize the incoming URL value before comparing it with filenames.
  safe_unique_id = secure_filename(unique_id)

  # If the URL value becomes empty after sanitizing, there is no valid file.
  if not safe_unique_id:
    return None

  # Convert the output folder to a Path for filesystem lookup.
  output_path = Path(output_folder)

  # If generated_flyers does not exist yet, there cannot be a generated file.
  if not output_path.exists():
    return None

  # Find generated files that start with the UUID followed by a dash.
  matches = sorted(
    path for path in output_path.iterdir()
    if path.is_file() and path.name.startswith(f"{safe_unique_id}-")
  )

  # If a matching file exists, return the first one; otherwise return None.
  return matches[0] if matches else None
