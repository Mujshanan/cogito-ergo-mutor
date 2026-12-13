#!/usr/bin/env python3
"""Single entry point for the four-engine Sentient Manuscript pipeline."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    command = [sys.executable, str(ROOT / "scripts" / "build.py"), *sys.argv[1:]]
    subprocess.run(command, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
