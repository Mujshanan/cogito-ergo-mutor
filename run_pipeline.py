#!/usr/bin/env python3
"""Single entry point for the four-engine Sentient Manuscript pipeline.

Python computes one edition state and coordinates:
  1. the tiny ML identity model,
  2. MetaFont glyph/font generation,
  3. MetaPost illustration generation,
  4. Typst PDF composition and validation metadata.

The implementation lives in scripts/build.py; this stable root-level runner
keeps local use and CI invocation simple.
"""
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
