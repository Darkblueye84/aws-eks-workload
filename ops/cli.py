from __future__ import annotations

import shutil
from pathlib import Path

import click

from ops.render import ROOT, render_manifests

ENV_CHOICES = ("dev", "staging", "prod")


@click.group()
def cli():
    """Kubernetes manifest tooling for aws-eks-workload."""


@cli.command("render")
@click.option("--env", type=click.Choice(ENV_CHOICES), required=True)
@click.option("--image", default=None, help="Container image URI (overrides values file)")
@click.option("--out", default="dist", show_default=True, type=click.Path())
def render_cmd(env: str, image: str | None, out: str):
    """Render Jinja2 manifests from values/{env}.yaml into --out."""
    out_dir = Path(out)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    render_manifests(env, image=image, out_dir=out_dir)
    click.echo(f"rendered {env} manifests -> {out_dir.resolve()}")


@cli.command("validate-values")
@click.option("--env", type=click.Choice(ENV_CHOICES), required=True)
def validate_values(env: str):
    from ops.render import load_values

    cfg = load_values(env)
    click.echo(yaml_dump(cfg))


def yaml_dump(data):
    import yaml

    return yaml.safe_dump(data, sort_keys=False)


if __name__ == "__main__":
    cli()