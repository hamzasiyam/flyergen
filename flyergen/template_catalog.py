"""Template catalog helpers."""

from pathlib import Path


def humanize_template_name(filename):
  """Return a readable display name for a template filename."""
  stem = Path(filename).stem.replace("_", "-")
  return stem.replace("-", " ").title()


def list_flyer_templates(template_folder):
  """List available DOCX flyer templates."""
  folder = Path(template_folder)
  if not folder.exists():
    return []

  templates = []
  for index, path in enumerate(sorted(folder.glob("*.docx")), start=1):
    templates.append({
      "id": path.name,
      "number": index,
      "name": humanize_template_name(path.name),
    })
  return templates


def resolve_template_selection(selection, template_folder):
  """Resolve a one-based template number or filename to a template filename."""
  if selection is None:
    return ""

  templates = list_flyer_templates(template_folder)
  selection_text = str(selection).strip()

  if selection_text.isdigit():
    template_number = int(selection_text)
    if 1 <= template_number <= len(templates):
      return templates[template_number - 1]["id"]
    raise ValueError(
      f"Flyer number must be between 1 and {len(templates)}.")

  return selection_text
