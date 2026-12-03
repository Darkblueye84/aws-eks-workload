from pathlib import Path

import yaml
from click.testing import CliRunner

from ops.cli import cli


def test_render_staging(tmp_path):
    runner = CliRunner()
    out = tmp_path / "dist"
    image = "123456789012.dkr.ecr.eu-south-1.amazonaws.com/aws-eks-workload:1"
    result = runner.invoke(cli, ["render", "--env", "staging", "--image", image, "--out", str(out)])
    assert result.exit_code == 0, result.output
    dep = out / "deployment.yaml"
    assert dep.exists()
    text = dep.read_text()
    assert image in text
    assert "staging" in text
    assert "__IMAGE__" not in text
    docs = list(yaml.safe_load_all((out / "hpa.yaml").read_text()))
    assert any(d and d.get("kind") == "HorizontalPodAutoscaler" for d in docs)


def test_render_dev_hpa_disabled(tmp_path):
    runner = CliRunner()
    out = tmp_path / "dist"
    result = runner.invoke(
        cli,
        [
            "render",
            "--env",
            "dev",
            "--image",
            "123.dkr.ecr.eu-south-1.amazonaws.com/demo:dev",
            "--out",
            str(out),
        ],
    )
    assert result.exit_code == 0
    hpa_text = (out / "hpa.yaml").read_text()
    assert "HPA disabled" in hpa_text or "HorizontalPodAutoscaler" not in hpa_text