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
  for path in sorted(folder.glob("*.docx")):
    templates.append({
      "id": path.name,
      "name": humanize_template_name(path.name),
    })
  return templates
