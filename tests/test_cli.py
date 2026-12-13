"""Command-line interface smoke tests."""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_root_runner_exposes_pdf_output_and_identity_options():
    result = subprocess.run(
        [sys.executable, str(ROOT / "run_pipeline.py"), "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "--mode" in result.stdout
    assert "--identity" in result.stdout
    assert "--output" in result.stdout


def test_root_runner_is_the_public_entry_point():
    source = (ROOT / "run_pipeline.py").read_text(encoding="utf-8")
    assert "scripts" in source
    assert "build.py" in source
