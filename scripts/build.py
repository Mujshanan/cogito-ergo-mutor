#!/usr/bin/env python3
"""Build the Sentient Manuscript PDF from a timestamped state."""
from __future__ import annotations

import argparse
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build"
OUTPUT = ROOT / "output"
TZ = ZoneInfo("Africa/Khartoum")
DEFAULT_EPOCH = 1797185940


def build_time(mode: str) -> datetime:
    raw = os.environ.get("SOURCE_DATE_EPOCH")
    if mode == "frozen":
        epoch = int(raw) if raw is not None else DEFAULT_EPOCH
        return datetime.fromtimestamp(epoch, timezone.utc).astimezone(TZ)
    if raw is not None:
        raise SystemExit("Live mode refuses SOURCE_DATE_EPOCH; unset it first.")
    return datetime.now(TZ)


def run(command: list[str], *, cwd: Path = ROOT, env: dict[str, str] | None = None) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, env=env, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("frozen", "live"), default="frozen")
    args = parser.parse_args()

    BUILD.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True)
    dt = build_time(args.mode)
    day_of_month = dt.day / (dt.replace(day=28).replace(day=1).replace(month=dt.month % 12 + 1, year=dt.year + (dt.month == 12)) - dt.replace(day=1)).days if False else dt.day / 31
    # Normalize the day by the actual number of days in this month.
    import calendar
    day_of_month = dt.day / calendar.monthrange(dt.year, dt.month)[1]
    tod = (dt.hour + dt.minute / 60 + dt.second / 3600) / 24
    h = (0.8 * tod + 0.5 * day_of_month) / 1.3
    stroke_weight = 0.5 + 1.5 * h
    slant = -12 + 24 * h

    (BUILD / "temporal_state.mp").write_text(
        f"h := {h:.12f};\nslant := {slant:.12f};\nstroke_weight := {stroke_weight:.12f};\n",
        encoding="utf-8",
    )
    timestamp = dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    (BUILD / "state.tex").write_text(
        f"\\def\\BuildTimestamp{{{timestamp}}}\n"
        f"\\def\\BuildMode{{{args.mode}}}\n"
        f"\\def\\TemporalH{{{h:.6f}}}\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["SOURCE_DATE_EPOCH"] = str(int(dt.astimezone(timezone.utc).timestamp()))
    run(["mpost", "-interaction=nonstopmode", str(ROOT / "metapost" / "temporal_scene.mp")], cwd=BUILD, env=env)
    run(["epstopdf", "temporal_scene-1.eps", "--outfile=temporal_scene-1.pdf"], cwd=BUILD, env=env)
    run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "document/paper.tex"], cwd=ROOT, env=env)
    pdf = ROOT / "paper.pdf"
    if not pdf.exists():
        raise SystemExit("XeLaTeX did not produce paper.pdf")
    target = OUTPUT / "sentient-manuscript.pdf"
    target.write_bytes(pdf.read_bytes())
    pdf.unlink()
    print(f"Built {target} ({timestamp}; h={h:.6f})")


if __name__ == "__main__":
    main()
