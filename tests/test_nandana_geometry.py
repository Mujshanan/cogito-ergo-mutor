from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from engine.nandana_geometry import (
    radius_from_half_angle,
    radius_from_horizon_dip,
)
from scripts.reconstruct_nandana import reconstruct

ROOT = Path(__file__).resolve().parents[1]
RECORD_PATH = ROOT / "research" / "records" / "nandana-earth-measurement.json"


def test_published_geometry_value_for_al_qanun_height() -> None:
    result = radius_from_horizon_dip(652.05, 34.0)
    assert result.radius_cubits == pytest.approx(13_331_626.1236, rel=1e-10)
    assert result.d_radius_d_height == pytest.approx(result.radius_cubits / 652.05)


def test_independent_half_angle_identity_matches_direct_formula() -> None:
    for height in (652.05, 652.055, 652.0661111111111, 652.1480555555556):
        direct = radius_from_horizon_dip(height, 34.0).radius_cubits
        alternate = radius_from_half_angle(height, 34.0)
        assert alternate == pytest.approx(direct, rel=2e-12)


def test_analytic_sensitivities_match_central_finite_differences() -> None:
    height = 652.05
    dip = 34.0
    result = radius_from_horizon_dip(height, dip)

    dh = 1e-4
    fd_height = (
        radius_from_horizon_dip(height + dh, dip).radius_cubits
        - radius_from_horizon_dip(height - dh, dip).radius_cubits
    ) / (2 * dh)
    assert result.d_radius_d_height == pytest.approx(fd_height, rel=1e-8)

    da = 1e-4  # arcminutes
    fd_angle = (
        radius_from_horizon_dip(height, dip + da).radius_cubits
        - radius_from_horizon_dip(height, dip - da).radius_cubits
    ) / (2 * da)
    assert result.d_radius_d_dip_arcminute == pytest.approx(fd_angle, rel=1e-7)


def test_relative_sensitivities_expose_angle_dominance() -> None:
    result = radius_from_horizon_dip(652.05, 34.0)
    assert result.relative_sensitivity_height == pytest.approx(1.0)
    assert result.relative_sensitivity_dip_arcminute == pytest.approx(-2.0000815, rel=1e-6)


@pytest.mark.parametrize(
    ("height", "dip"),
    [(0, 34), (-1, 34), (math.inf, 34), (652, 0), (652, 5400), (652, math.nan)],
)
def test_invalid_inputs_are_rejected(height: float, dip: float) -> None:
    with pytest.raises(ValueError):
        radius_from_horizon_dip(height, dip)


def test_record_reconstruction_preserves_all_height_variants() -> None:
    raw = RECORD_PATH.read_bytes()
    record = json.loads(raw)
    report = reconstruct(record, raw)
    assert report["observation"]["dip_arcminutes"] == 34
    assert len(report["height_variants"]) == 4
    assert {item["original_notation"] for item in report["height_variants"]} == {
        "652 + 1/20", "652;3,18", "652;3,58", "652;8,53"
    }
    assert report["record_sha256"]
    assert "not labelled" in report["interpretation_warning"]
