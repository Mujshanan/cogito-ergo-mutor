#!/usr/bin/env python3
"""Build The Sentient Manuscript using Python, MetaPost, and Typst."""
from __future__ import annotations

import argparse
import calendar
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.classifier import predict

BUILD = ROOT / "build"
OUTPUT = ROOT / "output"
TYPST = ROOT / "typst"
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

    for executable in ("mpost", "epstopdf", "pdftocairo", "typst", "mftrace"):
        if shutil.which(executable) is None:
            raise SystemExit(f"Required executable not found on PATH: {executable}")

    BUILD.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True)
    TYPST.mkdir(exist_ok=True)

    dt = build_time(args.mode)
    days_in_month = calendar.monthrange(dt.year, dt.month)[1]
    day_fraction = dt.day / days_in_month
    tod = (dt.hour + dt.minute / 60 + dt.second / 3600) / 24
    h = (0.8 * tod + 0.5 * day_fraction) / 1.3
    stroke_weight = 0.5 + 1.5 * h
    slant = -12 + 24 * h
    timestamp = dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    identity = predict(tod, day_fraction)

    state = {
        "timestamp": timestamp,
        "timezone": "Africa/Khartoum",
        "mode": args.mode,
        "temporal_h": round(h, 12),
        "stroke_weight": round(stroke_weight, 12),
        "slant_degrees": round(slant, 12),
        "identity": identity["identity"],
        "identity_probabilities": identity["probabilities"],
        "identity_model": identity["model"],
        "training_examples": identity["training_examples"],
    }
    (BUILD / "state.json").write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    (BUILD / "temporal_state.mp").write_text(
        f"h := {h:.12f};\nslant := {slant:.12f};\nstroke_weight := {stroke_weight:.12f};\n",
        encoding="utf-8",
    )
    (BUILD / "temporal_params.mf").write_text(
        f"pen_w# := {0.45 + 0.55 * h:.12f}pt#;\n", encoding="utf-8"
    )
    (TYPST / "state.typ").write_text(
        f'#let build_timestamp = "{timestamp}"\n'
        f'#let build_mode = "{args.mode}"\n'
        f"#let temporal_h = {h:.12f}\n"
        f"#let stroke_weight = {stroke_weight:.12f}\n"
        f"#let slant_degrees = {slant:.12f}\n"
        f'#let identity = "{identity["identity"]}"\n'
        f"#let p_surge = {identity['probabilities']['SURGE']:.12f}\n"
        f"#let p_memini = {identity['probabilities']['MEMINI']:.12f}\n"
        f"#let p_redeo = {identity['probabilities']['REDEO']:.12f}\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["SOURCE_DATE_EPOCH"] = str(int(dt.astimezone(timezone.utc).timestamp()))
    env["MFINPUTS"] = f"{ROOT / 'metafont'}:{BUILD}:" + env.get("MFINPUTS", "")
    run(["mftrace", "--formats=ttf", "--simplify", "--define=FamilyName=Sentient", "sentient"], cwd=BUILD, env=env)
    generated_font = BUILD / "sentient.ttf"
    if not generated_font.exists() or generated_font.stat().st_size == 0:
        raise SystemExit("MetaFont conversion did not produce build/sentient.ttf.")
    font_dir = ROOT / "fonts" / "generated"
    font_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(generated_font, font_dir / "sentient.ttf")
    run(["mpost", "-interaction=nonstopmode", str(ROOT / "metapost" / "temporal_scene.mp")], cwd=BUILD, env=env)
    run(["epstopdf", "temporal_scene-1.eps", "--outfile=temporal_scene-1.pdf"], cwd=BUILD, env=env)
    run(["pdftocairo", "-svg", "temporal_scene-1.pdf", "temporal_scene-1.svg"], cwd=BUILD, env=env)

    target = OUTPUT / "sentient-manuscript.pdf"
    run(["typst", "compile", "--root", str(ROOT), "--font-path", str(ROOT / "fonts" / "generated"), str(TYPST / "main.typ"), str(target)], cwd=ROOT, env=env)
    if not target.exists() or target.stat().st_size == 0:
        raise SystemExit("Typst did not produce a non-empty PDF.")
    print(f"Built {target} ({timestamp}; h={h:.6f}; mode={args.mode})")


if __name__ == "__main__":
    main()
