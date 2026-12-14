#!/usr/bin/env python3
"""Build The Sentient Manuscript using Python, MetaFont, MetaPost, and Typst."""
from __future__ import annotations

import argparse
import calendar
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.classifier import (STATE_ORDER, PROFILES, gaussian_hour, solar_mlp,
                              legacy_synthetic_softmax)
from engine.historical_state import DEFAULT_BIRUNI_RECORD, load_historical_record, historical_visual_state

BUILD = ROOT / "build"
OUTPUT = ROOT / "output"
TYPST = ROOT / "typst"
TZ = ZoneInfo("Africa/Khartoum")
DEFAULT_EPOCH = 1797185940
SOURCE_FILES = (
    "run_pipeline.py",
    "scripts/build.py",
    "engine/classifier.py",
    "engine/historical_state.py",
    "research/records/al-biruni-mechanical-calendar.json",
    "research/schemas/historical-observation.schema.json",
    "engine/state_profiles.json",
    "engine/solar_mlp_weights.json",
    "scripts/train_solar_mlp.py",
    "scripts/compare_classifiers.py",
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
        BUILD / "edition_record.json",
        BUILD / "historical_observation.json",
        BUILD / "classifier_comparison.json",
        BUILD / "rule_vs_solar_annual.png",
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
    parser.add_argument("--model", choices=("gaussian", "solar_mlp"), default="solar_mlp",
                        help="Select the temporal conditioning model.")
    parser.add_argument("--source", choices=("temporal", "biruni"), default="temporal",
                        help="Condition the edition on its release time or a historical source record.")
    parser.add_argument("--historical-record", type=Path, default=DEFAULT_BIRUNI_RECORD,
                        help="Historical JSON record used with --source biruni.")
    parser.add_argument("--timestamp", help="Optional ISO-8601 timestamp with UTC offset.")
    parser.add_argument("--identity", choices=STATE_ORDER,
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
    if args.timestamp:
        parsed = datetime.fromisoformat(args.timestamp)
        if parsed.tzinfo is None:
            raise SystemExit("--timestamp must include a UTC offset.")
        dt = parsed.astimezone(TZ)
    day_of_year = dt.timetuple().tm_yday
    decimal_hour = dt.hour + dt.minute / 60 + dt.second / 3600
    timestamp = dt.isoformat(timespec="seconds")
    # The three-model comparison is a fixed historical exhibit, not a live
    # prediction: all rows refer to the same 20:19 Africa/Khartoum observation.
    exhibit_day = datetime(2026, 12, 13, 20, 19, tzinfo=TZ)
    exhibit_doy = exhibit_day.timetuple().tm_yday
    exhibit_hour = exhibit_day.hour + exhibit_day.minute / 60
    exhibit_tod = exhibit_hour / 24
    exhibit_day_fraction = exhibit_day.day / calendar.monthrange(
        exhibit_day.year, exhibit_day.month
    )[1]
    historical_result = legacy_synthetic_softmax(exhibit_tod, exhibit_day_fraction)
    gaussian_result = gaussian_hour(exhibit_hour)
    solar_result = solar_mlp(exhibit_doy, exhibit_hour)
    historical_record = None
    historical_record_sha256 = None
    if args.source == "biruni":
        historical_record_path = args.historical_record.expanduser().resolve()
        historical_record = load_historical_record(historical_record_path)
        historical_record_sha256 = sha256(historical_record_path)
        shutil.copyfile(historical_record_path, BUILD / "historical_observation.json")
        model_result = historical_visual_state(historical_record)
    else:
        stale_historical = BUILD / "historical_observation.json"
        if stale_historical.exists():
            stale_historical.unlink()
        model_result = gaussian_result if args.model == "gaussian" else solar_result
    selected_identity = args.identity or model_result["chosen_state"]
    blended = dict(model_result["blended_parameters"])
    glyph = dict(PROFILES[selected_identity]) if args.identity else dict(blended)
    # One six-state signal drives the glyphs and the astronomical illustration.
    state_coordinate = sum(i * model_result["probabilities"][name]
                           for i, name in enumerate(STATE_ORDER)) / (len(STATE_ORDER) - 1)
    temporal_stroke = glyph["weight"]
    temporal_slant = math.degrees(math.atan(glyph["slant"]))
    pen_width_pt = 0.45 * glyph["weight"]

    edition_record = {
        "schema": "sentient-edition-record-v1",
        "timezone": "Africa/Khartoum",
        "timestamp": timestamp,
        "chosen_state": selected_identity,
        "model_prediction": model_result["chosen_state"],
        "probabilities": {k: round(v, 3) for k, v in model_result["probabilities"].items()},
        "blended_parameters": {k: round(v, 3) for k, v in blended.items()},
        "applied_parameters": {k: round(v, 3) for k, v in glyph.items()},
        "model_id": model_result["model_id"],
        "seed": model_result.get("metadata", {}).get("seed"),
        "source_mode": args.source,
        "historical_record_id": historical_record.get("record_id") if historical_record else None,
        "historical_record_sha256": historical_record_sha256,
    }
    canonical_record = json.dumps(edition_record, sort_keys=True,
                                  separators=(",", ":"), ensure_ascii=False)
    edition_record["record_sha256"] = hashlib.sha256(
        canonical_record.encode("utf-8")
    ).hexdigest()
    (BUILD / "edition_record.json").write_text(
        json.dumps(edition_record, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    state = {
        "timestamp": timestamp, "timezone": "Africa/Khartoum",
        "mode": args.mode, "model_id": model_result["model_id"],
        "model_prediction": model_result["chosen_state"],
        "identity": selected_identity, "identity_override": args.identity,
        "probabilities": {k: round(v, 3) for k, v in model_result["probabilities"].items()},
        "blended_parameters": {k: round(v, 3) for k, v in blended.items()},
        "applied_parameters": {k: round(v, 3) for k, v in glyph.items()},
        "seed": edition_record["seed"],
        "record_sha256": edition_record["record_sha256"],
        "solar_metadata": model_result.get("metadata", {}) if args.source == "temporal" else {},
        "source_mode": args.source,
        "historical_metadata": model_result.get("metadata", {}) if historical_record else {},
        "historical_record_sha256": historical_record_sha256,
        "state_coordinate": state_coordinate,
        "illustration_stroke_weight": temporal_stroke,
        "illustration_slant_degrees": temporal_slant,
        "metafont_pen_width_pt": pen_width_pt,
    }
    (BUILD / "state.json").write_text(
        json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (BUILD / "temporal_state.mp").write_text(
        f"state_coordinate := {state_coordinate:.12f};\nslant := {temporal_slant:.12f};\n"
        f"stroke_weight := {temporal_stroke:.12f};\n", encoding="utf-8"
    )
    (BUILD / "temporal_params.mf").write_text(
        f"pen_w# := {pen_width_pt:.12f}pt#;\n"
        f"glyph_width := {glyph['spacing']:.12f};\n"
        f"glyph_slant := {glyph['slant']:.12f};\n"
        f"sun_terminal := {glyph['sun_terminal']:.12f};\n", encoding="utf-8"
    )
    probability_vars = "".join(
        f"#let p_{name.lower()} = {model_result['probabilities'][name]:.3f}\n"
        for name in STATE_ORDER
    )
    record_lines = [
        ("Source mode", args.source),
        ("Historical record", historical_record["record_id"] if historical_record else "none"),
        ("Historical source work", historical_record["source_work"]["title"] if historical_record else "none"),
        ("Record type", historical_record["record_type"] if historical_record else "none"),
        ("Historical date", str(historical_record["historical_date"]["value"] or "not specified") if historical_record else "none"),
        ("Historical record SHA-256", historical_record_sha256 or "none"),
        ("Timezone", edition_record["timezone"]),
        ("Timestamp", edition_record["timestamp"]),
        ("Chosen state", selected_identity),
        ("Model", edition_record["model_id"]),
        ("Seed", "none" if edition_record["seed"] is None else str(edition_record["seed"])),
        ("Probability vector", ", ".join(f"{k}={v:.3f}" for k,v in edition_record["probabilities"].items())),
        ("Blended parameters", ", ".join(f"{k}={v:.3f}" for k,v in blended.items())),
        ("Applied parameters", ", ".join(f"{k}={v:.3f}" for k,v in glyph.items())),
        ("Record SHA-256", edition_record["record_sha256"]),
    ]
    record_typst = "".join(
        f"#text(size: 7pt)[{label}: {value}]\n" for label,value in record_lines
    )
    (TYPST / "state.typ").write_text(
        f'#let build_timestamp = "{timestamp}"\n'
        f'#let build_mode = "{args.mode}"\n'
        f'#let model_id = "{model_result["model_id"]}"\n'
        f'#let source_mode = "{args.source}"\n'
        f'#let identity = "{selected_identity}"\n'
        f"#let state_coordinate = {state_coordinate:.3f}\n"
        f"#let illustration_stroke = {temporal_stroke:.3f}\n"
        f"#let illustration_slant = {temporal_slant:.3f}\n"
        f"#let glyph_width = {glyph['spacing']:.3f}\n"
        f"#let glyph_slant = {glyph['slant']:.3f}\n"
        f"#let glyph_stroke_scale = {glyph['weight']:.3f}\n"
        f"#let glyph_sun_terminal = {glyph['sun_terminal']:.3f}\n"
        f'#let historical_state = "{historical_result["chosen_state"]}"\n'
        f"#let historical_probability = {max(historical_result['probabilities'].values()):.3f}\n"
        f'#let gaussian_state = "{gaussian_result["chosen_state"]}"\n'
        f"#let gaussian_probability = {max(gaussian_result['probabilities'].values()):.3f}\n"
        f'#let solar_state = "{solar_result["chosen_state"]}"\n'
        f"#let solar_probability = {max(solar_result['probabilities'].values()):.3f}\n"
        f'#let edition_hash = "{edition_record["record_sha256"]}"\n'
        + probability_vars + f"#let edition_record_block = [{record_typst}]\n",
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

    run([sys.executable, str(ROOT / "scripts" / "compare_classifiers.py"),
         "--year", str(dt.year), "--hour", "18.5"], cwd=ROOT, env=env)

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
