"""Contract tests for the isolated Python-native prototype."""
import math

import pytest

pytest.importorskip("matplotlib")

from prototype.python_native_edition import (
    GLYPH, STATES, build_pdf, canonical_sha256, edition, parse_args,
)

def test_all_six_states_have_glyph_coverage():
    assert set(STATES) == {"AURORA", "SURGE", "MEMINI", "REDEO", "VESPER", "NOX"}
    for word in STATES:
        assert set(word) <= set(GLYPH)

@pytest.mark.parametrize("hour", [0.0, 6.0, 9.0, 13.0, 16.0, 18.5, 22.0, 23.999])
def test_probabilities_are_normalized_and_finite(hour):
    _, probabilities, parameters = edition(hour)
    assert math.isclose(sum(probabilities.values()), 1.0, abs_tol=1e-12)
    assert all(math.isfinite(value) and value >= 0 for value in probabilities.values())
    assert all(math.isfinite(value) for value in parameters.values())

@pytest.mark.parametrize("hour", [-0.1, 24.0, float("nan"), float("inf")])
def test_hour_override_rejects_invalid_values(hour):
    with pytest.raises(SystemExit):
        parse_args(["--hour", str(hour)])

def test_identity_centers_select_their_named_states():
    for name, state in STATES.items():
        assert edition(state["center"])[0] == name

def test_canonical_hash_is_key_order_independent():
    assert canonical_sha256({"a": 1, "b": 2}) == canonical_sha256({"b": 2, "a": 1})

def test_build_pdf_writes_pdf_and_hash_bound_record(tmp_path):
    output = tmp_path / "sample.pdf"
    record = build_pdf(13.0, "Africa/Khartoum", output)
    assert output.is_file() and output.stat().st_size > 0
    assert record["chosen"] == "MEMINI"
    assert record["pdf"]["sha256"]
    assert record["record_sha256"] == canonical_sha256({
        key: value for key, value in record.items() if key != "record_sha256"
    })
