"""Deterministic visual-state adapter for source-graded historical records.

The output is an editorial visualization vector, not a model of al-Biruni's
mental state and not a scientific inference about historical accuracy.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engine.classifier import result

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BIRUNI_RECORD = ROOT / "research" / "records" / "al-biruni-mechanical-calendar.json"


def load_historical_record(path: str | Path = DEFAULT_BIRUNI_RECORD) -> dict[str, Any]:
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    if record.get("schema") != "cogito-historical-record-v1":
        raise ValueError("Unsupported historical record schema")
    if record.get("editorial_status", {}).get("visual_mapping_only") is not True:
        raise ValueError("Historical record must explicitly permit visual mapping only")
    return record


def historical_visual_state(record: dict[str, Any]) -> dict[str, Any]:
    """Map documented instrument features to the existing six-state interface.

    Scores are transparent editorial channels:
      AURORA: normalized gear count
      SURGE: proportion of odd-toothed wheels
      MEMINI: closeness of the reported sidereal-month ratio to its comparator
      REDEO: closeness of the reported two-synodic-month ratio
      VESPER: closeness of the reported tropical-year ratio
      NOX: largest relative discrepancy (a visible tension channel)

    The scores are normalized by classifier.result(); they are not probabilities
    of historical truth or model confidence.
    """
    instrument = record["instrument"]
    teeth = instrument["gear_teeth"]
    if not teeth or any(not isinstance(n, int) or n <= 0 for n in teeth):
        raise ValueError("gear_teeth must contain positive integers")

    outputs = {item["quantity"]: item for item in record["reported_outputs"]}
    required = (
        "sidereal lunar month",
        "tropical year represented by the solar wheel",
        "two successive synodic months",
    )
    if any(name not in outputs for name in required):
        raise ValueError("Historical record is missing a required cycle output")

    errors: dict[str, float] = {}
    for name in required:
        item = outputs[name]
        comparison = item.get("comparison_value")
        if comparison is None or comparison <= 0:
            raise ValueError(f"Missing positive comparison_value for {name}")
        errors[name] = abs(item["reported_value"] - comparison) / comparison

    gear_count = len(teeth)
    odd_fraction = sum(n % 2 for n in teeth) / gear_count
    sidereal = 1.0 / (1.0 + 100.0 * errors[required[0]])
    tropical = 1.0 / (1.0 + 100.0 * errors[required[1]])
    synodic = 1.0 / (1.0 + 100.0 * errors[required[2]])
    largest_error = max(errors.values())

    scores = [
        min(gear_count / 8.0, 1.0),
        odd_fraction,
        sidereal,
        synodic,
        tropical,
        min(100.0 * largest_error, 1.0),
    ]
    metadata = {
        "record_id": record["record_id"],
        "record_type": record["record_type"],
        "mapping_id": "biruni_mechanical_calendar_visual_v1",
        "interpretation": "editorial_visual_encoding_only",
        "historical_date": record["historical_date"],
        "source_work": record["source_work"]["title"],
        "gear_count": gear_count,
        "gear_teeth": teeth,
        "relative_cycle_discrepancies": errors,
        "score_labels": [
            "gear_count", "odd_tooth_fraction", "sidereal_closeness",
            "synodic_closeness", "tropical_closeness", "largest_cycle_discrepancy",
        ],
    }
    return result("biruni_mechanical_calendar_visual_v1", scores, metadata)
