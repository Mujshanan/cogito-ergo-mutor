#!/usr/bin/env python3
"""Build The Sentient Manuscript using Python, MetaFont, MetaPost, and Typst."""
from __future__ import annotations

import argparse
import calendar
import hashlib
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

from engine.classifier import GLYPH_PROFILES, LABELS, predict

BUILD = ROOT / "build"
OUTPUT = ROOT / "output"
TYPST = ROOT / "typst"
TZ = ZoneInfo("Africa/Khartoum")
DEFAULT_EPOCH = 1797185940
SOURCE_FILES = (
    "run_pipeline.py",
    "scripts/build.py",
    "engine/classifier.py",
    "metafont/sentient.mf",
    "metapost/temporal_scene.mp",
    "typst/main.typ",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def tool_version(executable: str) -> str:
    path = shutil.which(executable)
    if path is None:
        return "not-found"
    try:
        result = subprocess.run(
            [path, "--version"], capture_output=True, text=True, check=False
        )
        output = (result.stdout or result.stderr).strip().splitlines()
        return output[0][:300] if output else f"available:{path}"
    except OSError as exc:
        return f"available:{path}; version-error:{exc.__class__.__name__}"


def git_revision() -> str:
    if os.environ.get("GITHUB_SHA"):
        return os.environ["GITHUB_SHA"]
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
            text=True, check=True,
        )
        return result.stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_manifest(dt: datetime, mode: str, state: dict, target: Path) -> None:
    """Write deterministic provenance and hashes; exclude the manifest itself."""
    artifacts = []
    candidates = (
        BUILD / "state.json",
        BUILD / "temporal_state.mp",
        BUILD / "temporal_params.mf",
        BUILD / "temporal_scene-1.eps",
        BUILD / "temporal_scene-1.pdf",
        BUILD / "temporal_scene-1.svg",
        BUILD / "sentient.ttf",
        ROOT / "fonts" / "generated" / "sentient.ttf",
        TYPST / "state.typ",
        target,
    )
    for path in candidates:
        if path.is_file():
            artifacts.append({
                "path": path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path),
                "size_bytes": path.stat().st_size,
                "sha256": sha256(path),
            })

    source_hashes = {
        name: sha256(ROOT / name)
        for name in SOURCE_FILES
        if (ROOT / name).is_file()
    }
    manifest = {
        "schema": "cogito-ergo-mutor-run-manifest-v2",
        # This is the edition's logical build time, not the wall-clock time
        # at which the manifest happened to be written.
        "build_time_utc": dt.astimezone(timezone.utc).isoformat(),
        "effective_source_date_epoch": int(dt.astimezone(timezone.utc).timestamp()),
        "mode": mode,
        "timezone": "Africa/Khartoum",
        "git_commit": git_revision(),
        "python_version": sys.version.split()[0],
        "tools": {
            name: tool_version(name)
            for name in ("mpost", "mftrace", "typst", "epstopdf", "pdftocairo")
        },
        "source_sha256": source_hashes,
        "state": state,
        "artifacts": artifacts,
    }
    (BUILD / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate The Sentient Manuscript PDF and provenance manifest."
    )
    parser.add_argument("--mode", choices=("frozen", "live"), default="frozen",
                        help="Use a reproducible timestamp or the current local time.")
    parser.add_argument("--identity", choices=LABELS,
                        help="Override the classifier's winning identity.")
    parser.add_argument("--output", type=Path,
                        default=OUTPUT / "sentient-manuscript.pdf",
                        help="Destination PDF path (default: output/sentient-manuscript.pdf).")
    args = parser.parse_args()
    target = args.output.expanduser()
    target = target.resolve() if target.is_absolute() else (ROOT / target).resolve()

    required = ("mpost", "epstopdf", "pdftocairo", "typst", "mftrace")
    missing = [name for name in required if shutil.which(name) is None]
    if missing:
        raise SystemExit("Required executable(s) not found on PATH: " + ", ".join(missing))

    BUILD.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True)
    TYPST.mkdir(exist_ok=True)

    dt = build_time(args.mode)
    days_in_month = calendar.monthrange(dt.year, dt.month)[1]
    day_fraction = dt.day / days_in_month
    tod = (dt.hour + dt.minute / 60 + dt.second / 3600) / 24
    h = (0.8 * tod + 0.5 * day_fraction) / 1.3
    temporal_stroke = 0.5 + 1.5 * h
    temporal_slant = -12 + 24 * h
    timestamp = dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    model_result = predict(tod, day_fraction)
    selected_identity = args.identity or model_result["identity"]
    if args.identity:
        profile = GLYPH_PROFILES[selected_identity]
        glyph = {"stroke_scale": profile[0], "width_scale": profile[1],
                 "slant_tangent": profile[2]}
    else:
        glyph = model_result["glyph_parameters"]

    # The complete classifier probability vector, not just its winning label,
    # continuously controls the MetaFont pen, width, and slant.
    pen_width_pt = (0.45 + 0.55 * h) * glyph["stroke_scale"]
    state = {
        "timestamp": timestamp,
        "timezone": "Africa/Khartoum",
        "mode": args.mode,
        "temporal_h": round(h, 12),
        "temporal_stroke_weight": round(temporal_stroke, 12),
        "temporal_slant_degrees": round(temporal_slant, 12),
        "identity": selected_identity,
        "identity_classifier_prediction": model_result["identity"],
        "identity_override": args.identity,
        "identity_probabilities": model_result["probabilities"],
        "identity_model": model_result["model"],
        "training_examples": model_result["training_examples"],
        "training_data": model_result["training_data"],
        "training_data_sha256": model_result["training_data_sha256"],
        "glyph_parameters": glyph,
        "metafont_pen_width_pt": round(pen_width_pt, 12),
    }
    (BUILD / "state.json").write_text(
        json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (BUILD / "temporal_state.mp").write_text(
        f"h := {h:.12f};\nslant := {temporal_slant:.12f};\n"
        f"stroke_weight := {temporal_stroke:.12f};\n",
        encoding="utf-8",
    )
    (BUILD / "temporal_params.mf").write_text(
        f"pen_w# := {pen_width_pt:.12f}pt#;\n"
        f"glyph_width := {glyph['width_scale']:.12f};\n"
        f"glyph_slant := {glyph['slant_tangent']:.12f};\n",
        encoding="utf-8",
    )
    (TYPST / "state.typ").write_text(
        f'#let build_timestamp = "{timestamp}"\n'
        f'#let build_mode = "{args.mode}"\n'
        f"#let temporal_h = {h:.12f}\n"
        f"#let stroke_weight = {temporal_stroke:.12f}\n"
        f"#let slant_degrees = {temporal_slant:.12f}\n"
        f'#let identity = "{selected_identity}"\n'
        f"#let p_surge = {model_result['probabilities']['SURGE']:.12f}\n"
        f"#let p_memini = {model_result['probabilities']['MEMINI']:.12f}\n"
        f"#let p_redeo = {model_result['probabilities']['REDEO']:.12f}\n"
        f"#let glyph_width = {glyph['width_scale']:.12f}\n"
        f"#let glyph_slant = {glyph['slant_tangent']:.12f}\n"
        f"#let glyph_stroke_scale = {glyph['stroke_scale']:.12f}\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["SOURCE_DATE_EPOCH"] = str(int(dt.astimezone(timezone.utc).timestamp()))
    env["MFINPUTS"] = f"{ROOT / 'metafont'}:{BUILD}:" + env.get("MFINPUTS", "")
    run(
        ["mftrace", "--formats=ttf", "--simplify",
         "--define=FamilyName=Sentient", "sentient"],
        cwd=BUILD, env=env,
    )
    generated_font = BUILD / "sentient.ttf"
    if not generated_font.exists() or generated_font.stat().st_size == 0:
        raise SystemExit("MetaFont conversion did not produce build/sentient.ttf.")
    font_dir = ROOT / "fonts" / "generated"
    font_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(generated_font, font_dir / "sentient.ttf")

    run(
        ["mpost", "-interaction=nonstopmode",
         str(ROOT / "metapost" / "temporal_scene.mp")],
        cwd=BUILD, env=env,
    )
    run(
        ["epstopdf", "temporal_scene-1.eps",
         "--outfile=temporal_scene-1.pdf"],
        cwd=BUILD, env=env,
    )
    run(
        ["pdftocairo", "-svg", "temporal_scene-1.pdf",
         "temporal_scene-1.svg"],
        cwd=BUILD, env=env,
    )

    target.parent.mkdir(parents=True, exist_ok=True)
    run(
        ["typst", "compile", "--root", str(ROOT),
         "--font-path", str(font_dir), str(TYPST / "main.typ"), str(target)],
        cwd=ROOT, env=env,
    )
    if not target.exists() or target.stat().st_size == 0:
        raise SystemExit("Typst did not produce a non-empty PDF.")
    write_manifest(dt, args.mode, state, target)
    print(
        f"Built {target} ({timestamp}; identity={selected_identity}; "
        f"mode={args.mode})"
    )


if __name__ == "__main__":
    main()
