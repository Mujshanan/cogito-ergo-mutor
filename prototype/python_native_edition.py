#!/usr/bin/env python3
"""Generate a Python-native experimental edition of COGITO ERGO MUTOR.

This is a visual/classifier prototype. It does not replace the production
Python -> MetaFont + MetaPost -> Typst pipeline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]

def arc(cx: float, cy: float, rx: float, ry: float,
        a0: float, a1: float, n: int = 40) -> list[tuple[float, float]]:
    return [
        (cx + rx * math.cos(math.radians(a)),
         cy + ry * math.sin(math.radians(a)))
        for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))
    ]

GLYPH = {
    "A": [[(0, 0), (.35, 1), (.7, 0)], [(.14, .38), (.56, .38)]],
    "U": [[(0, 1), (0, .25)] + arc(.35, .25, .35, .25, 180, 360) + [(.7, 1)]],
    "R": [[(0, 0), (0, 1), (.42, 1)] + arc(.42, .76, .28, .24, 90, -90) + [(0, .52)],
          [(.34, .52), (.7, 0)]],
    "O": [arc(.35, .5, .35, .5, 0, 360)],
    "N": [[(0, 0), (0, 1), (.7, 0), (.7, 1)]],
    "X": [[(0, 0), (.7, 1)], [(0, 1), (.7, 0)]],
    "S": [arc(.35, .74, .3, .26, 60, 300) + arc(.35, .26, .3, .26, 120, -120)],
    "E": [[(.65, 1), (0, 1), (0, 0), (.65, 0)], [(0, .52), (.5, .52)]],
    "V": [[(0, 1), (.35, 0), (.7, 1)]],
    "P": [[(0, 0), (0, 1), (.42, 1)] + arc(.42, .76, .28, .24, 90, -90) + [(0, .52)]],
    "M": [[(0, 0), (0, 1), (.35, .45), (.7, 1), (.7, 0)]],
    "I": [[(.35, 0), (.35, 1)], [(.1, 1), (.6, 1)], [(.1, 0), (.6, 0)]],
    "G": [arc(.38, .5, .34, .5, 50, 340) + [(.72, .42), (.42, .42)]],
    "D": [[(0, 0), (0, 1), (.3, 1)] + arc(.3, .5, .4, .5, 90, -90) + [(0, 0)]],
}

STATES = {
    "AURORA": dict(center=6.0, weight=.6, slant=-12, sun=.40, space=.02, bg="#f3e9d2", fg="#2a2118"),
    "SURGE":  dict(center=9.0, weight=.9, slant=-6, sun=.80, space=.03, bg="#f7efdc", fg="#33270f"),
    "MEMINI": dict(center=13.0, weight=1.1, slant=0, sun=1.0, space=.04, bg="#fdf6e3", fg="#3a2c08"),
    "REDEO":  dict(center=16.0, weight=1.0, slant=6, sun=.70, space=.05, bg="#f2e3c8", fg="#3a2410"),
    "VESPER": dict(center=18.5, weight=1.3, slant=9, sun=.35, space=.07, bg="#3a3049", fg="#f2ead8"),
    "NOX":    dict(center=22.0, weight=1.5, slant=12, sun=.10, space=.10, bg="#10131f", fg="#f2ead8"),
}
PARAMETERS = ("weight", "slant", "sun", "space")

def edition(hour: float):
    """Return winning state, normalized Gaussian affinities, and blended style."""
    raw = {
        name: math.exp(
            -(min(abs(hour - state["center"]),
                  24.0 - abs(hour - state["center"])) ** 2) / (2 * 2.2 ** 2)
        )
        for name, state in STATES.items()
    }
    total = sum(raw.values())
    probabilities = {name: value / total for name, value in raw.items()}
    chosen = max(probabilities, key=probabilities.get)
    parameters = {
        parameter: sum(probabilities[name] * STATES[name][parameter] for name in STATES)
        for parameter in PARAMETERS
    }
    return chosen, probabilities, parameters

def draw_word(ax, word: str, parameters: dict, color: str) -> None:
    shear = math.tan(math.radians(parameters["slant"]))
    advance = .7 + parameters["space"] * 3
    x0 = -(advance * len(word) - parameters["space"] * 3) / 2
    for index, character in enumerate(word):
        for stroke in GLYPH[character]:
            xs = [x0 + index * advance + x + shear * y for x, y in stroke]
            ys = [y for _, y in stroke]
            ax.plot(xs, ys, color=color, linewidth=1.5 + 5 * parameters["weight"],
                    solid_capstyle="round", solid_joinstyle="round", zorder=3)
            for x, y in (stroke[0], stroke[-1]):
                ax.add_patch(plt.Circle(
                    (x0 + index * advance + x + shear * y, y),
                    .015 + .07 * parameters["sun"], color="#e8b34b", zorder=5
                ))

def panel(ax, hour: float):
    chosen, probabilities, parameters = edition(hour)
    state = STATES[chosen]
    ax.add_patch(Rectangle((-3.6, -.85), 7.2, 2.5, color=state["bg"], zorder=0))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-3.6, 3.6)
    ax.set_ylim(-.85, 1.65)
    draw_word(ax, chosen, parameters, state["fg"])
    probability_text = "  ".join(
        f"{name} {value:.2f}" for name, value in probabilities.items() if value > .01
    )
    ax.text(0, 1.42, probability_text, ha="center", fontsize=9,
            family="monospace", color=state["fg"], alpha=.75)
    ax.text(
        0, -.5,
        f"{hour:05.2f}  weight {parameters['weight']:.2f}  "
        f"slant {parameters['slant']:.1f}  sun {parameters['sun']:.2f}  "
        f"space {parameters['space']:.2f}",
        ha="center", fontsize=9, family="monospace",
        color=state["fg"], alpha=.9,
    )
    return chosen, probabilities, parameters

def canonical_sha256(data: dict) -> str:
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def build_pdf(hour: float, timezone: str, output: Path) -> dict:
    chosen, probabilities, parameters = edition(hour)
    figure, axes = plt.subplots(7, 1, figsize=(11, 15))
    panel(axes[0], hour)
    axes[0].set_title(
        f"Cogito, ergo mutor — {chosen} — {timezone}",
        fontsize=13, family="serif", pad=14,
    )
    for axis, state in zip(axes[1:], STATES.values()):
        panel(axis, state["center"])
    figure.tight_layout()

    output.parent.mkdir(parents=True, exist_ok=True)
    metadata = {
        "Title": "Cogito, ergo mutor — The Sentient Manuscript (Python prototype)",
        "Author": "COGITO ERGO MUTOR project",
        "Subject": "Deterministic temporal state and generative vector lettering prototype",
        "Creator": "prototype/python_native_edition.py",
        "CreationDate": None,
        "ModDate": None,
    }
    with PdfPages(output, metadata=metadata) as pdf:
        pdf.savefig(figure)
    plt.close(figure)

    source_hash = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    record = {
        "schema": "cogito-ergo-mutor-python-prototype-v1",
        "timezone": timezone,
        "hour": round(hour, 8),
        "chosen": chosen,
        "classifier": "deterministic Gaussian affinity; not trained ML",
        "probabilities": {name: round(value, 10) for name, value in probabilities.items()},
        "parameters": {name: round(value, 10) for name, value in parameters.items()},
        "source_sha256": source_hash,
        "pdf": {
            "path": output.name,
            "size_bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        },
    }
    record["record_sha256"] = canonical_sha256(record)
    return record

def parse_args(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(
        description="Generate a Python-native experimental Sentient Manuscript PDF."
    )
    parser.add_argument("--tz", default="Africa/Khartoum", help="IANA timezone.")
    parser.add_argument("--hour", type=float, default=None,
                        help="Override local hour in [0, 24) for repeatable editions.")
    parser.add_argument("--output", type=Path, default=ROOT / "prototype" / "output" / "paper.pdf",
                        help="PDF output path.")
    parser.add_argument("--record", type=Path, default=None,
                        help="JSON provenance path (default: PDF path with .json suffix).")
    args = parser.parse_args(argv)
    if args.hour is not None and (not math.isfinite(args.hour) or not 0 <= args.hour < 24):
        parser.error("--hour must be a finite number in the interval [0, 24).")
    try:
        ZoneInfo(args.tz)
    except (ZoneInfoNotFoundError, ValueError):
        parser.error(f"unknown IANA timezone: {args.tz}")
    return args

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    timezone = ZoneInfo(args.tz)
    now = datetime.now(timezone)
    hour = args.hour if args.hour is not None else (
        now.hour + now.minute / 60 + now.second / 3600
    )
    pdf_path = args.output.expanduser().resolve()
    record_path = (args.record.expanduser().resolve() if args.record
                   else pdf_path.with_suffix(".json"))
    record = build_pdf(hour, args.tz, pdf_path)
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
