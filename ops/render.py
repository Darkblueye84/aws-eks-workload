from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"
VALUES_DIR = ROOT / "values"


def load_values(env: str) -> dict[str, Any]:
    path = VALUES_DIR / f"{env}.yaml"
    if not path.is_file():
        raise FileNotFoundError(f"missing values file: {path}")
    with path.open(encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}
    data.setdefault("env", env)
    return data


def render_manifests(env: str, image: str | None = None, out_dir: Path | None = None) -> dict[str, str]:
    """Render all Jinja templates under templates/ for the given environment."""
    values = load_values(env)
    if image:
        values["image"] = image
    if "image" not in values or not values["image"]:
        raise ValueError("image is required (pass --image or set image in values YAML)")

    jinja = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        undefined=StrictUndefined,
        autoescape=False,
    )
    rendered: dict[str, str] = {}
    for template_path in sorted(TEMPLATES.glob("*.yaml.j2")):
        template = jinja.get_template(template_path.name)
        text = template.render(**values)
        # validate YAML
        list(yaml.safe_load_all(text))
        rendered[template_path.name.removesuffix(".j2")] = text

    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        for name, text in rendered.items():
            (out_dir / name).write_text(text, encoding="utf-8")

    return rendered