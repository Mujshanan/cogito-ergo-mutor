#!/usr/bin/env python3
"""Reconstruct the Nandana spherical-horizon geometry from its source record."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.nandana_geometry import radius_from_horizon_dip, result_dict

DEFAULT_RECORD = ROOT / "research" / "records" / "nandana-earth-measurement.json"


def parse_dip_arcminutes(notation: str) -> float:
    match = re.fullmatch(r"\s*0°\s*(\d+(?:\.\d+)?)′\s*", notation)
    if not match:
        raise ValueError(f"Unsupported historical dip notation: {notation!r}")
    return float(match.group(1))


def reconstruct(record: dict, record_bytes: bytes) -> dict:
    dip_items = [
        item for item in record["measurements"]
        if item["measurement_role"] == "directly_reported_observation"
        and "horizon dip" in item["quantity"].lower()
    ]
    if len(dip_items) != 1:
        raise ValueError("Expected exactly one directly reported horizon-dip measurement")
    dip_item = dip_items[0]
    dip_arcminutes = parse_dip_arcminutes(dip_item["reported_value"]["notation"])

    height_items = [
        item for item in record["measurements"]
        if item["quantity"].lower().startswith("perpendicular mountain height")
        and item["measurement_role"] in {"measured_length", "textual_variant"}
    ]
    if not height_items:
        raise ValueError("No source-controlled mountain-height readings found")

    variants = []
    for item in height_items:
        height = item["reported_value"]["normalized_value"]
        if not isinstance(height, (int, float)):
            raise ValueError(f"Height lacks a numeric normalization: {item['quantity']}")
        result = result_dict(radius_from_horizon_dip(float(height), dip_arcminutes))
        variants.append({
            "quantity": item["quantity"],
            "source_id": item["source_id"],
            "locator": item["locator"],
            "original_notation": item["reported_value"]["notation"],
            "unit": item["unit"],
            "reconstruction": result,
        })

    reported = [
        item for item in record["derived_quantities"]
        if item["status"] == "historically_reported"
    ]
    return {
        "schema": "nandana-geometry-reconstruction-v1",
        "record_id": record["record_id"],
        "record_sha256": hashlib.sha256(record_bytes).hexdigest(),
        "method": {
            "name": "spherical_horizon_tangent",
            "equation": "R = h*cos(alpha)/(1-cos(alpha))",
            "assumptions": [
                "spherical Earth",
                "mountain height is radial from the local reference sphere",
                "sightline is a straight tangent to the visible horizon",
                "reported dip angle is used as given",
            ],
            "excluded_effects": [
                "atmospheric refraction",
                "local terrain and geoid variation",
                "instrument calibration and reading error",
                "uncertainty not quantified by the historical sources",
            ],
        },
        "observation": {
            "dip_original_notation": dip_item["reported_value"]["notation"],
            "dip_arcminutes": dip_arcminutes,
            "dip_precision_note": dip_item["notes"],
            "height_unit": "source-specific cubit; no conversion to metres",
        },
        "height_variants": variants,
        "historically_reported_radius": reported,
        "interpretation_warning": (
            "The computed radius is a modern ideal-sphere reconstruction. "
            "Differences from historically reported results are not labelled "
            "errors until textual readings, units, and historical calculation "
            "procedures have been reconciled."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, default=DEFAULT_RECORD)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    raw = args.record.read_bytes()
    record = json.loads(raw)
    report = reconstruct(record, raw)
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
