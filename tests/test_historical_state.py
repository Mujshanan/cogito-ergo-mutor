import math

from engine.historical_state import (
    DEFAULT_BIRUNI_RECORD,
    historical_visual_state,
    load_historical_record,
)


def test_biruni_record_is_not_misidentified_as_tafhim():
    record = load_historical_record()
    assert record["record_type"] == "instrument_description"
    assert record["historical_date"]["precision"] == "unknown"
    assert "Isti'ab" in record["source_work"]["title"]
    assert "distinct from Kitab al-Tafhim" in record["source_work"]["work_relationship"]


def test_biruni_calendar_maps_to_existing_six_state_interface():
    record = load_historical_record(DEFAULT_BIRUNI_RECORD)
    first = historical_visual_state(record)
    second = historical_visual_state(record)

    assert first == second
    assert first["model_id"] == "biruni_mechanical_calendar_visual_v1"
    assert set(first["probabilities"]) == {
        "AURORA", "SURGE", "MEMINI", "REDEO", "VESPER", "NOX"
    }
    assert math.isclose(sum(first["probabilities"].values()), 1.0)
    assert set(first["blended_parameters"]) == {
        "weight", "slant", "sun_terminal", "spacing"
    }
    assert first["metadata"]["gear_teeth"] == [7, 10, 19, 24, 40, 48, 59, 59]
    assert first["metadata"]["interpretation"] == "editorial_visual_encoding_only"


def test_historical_mapping_does_not_claim_an_observation_timestamp():
    record = load_historical_record()
    state = historical_visual_state(record)
    assert state["metadata"]["historical_date"]["value"] is None
    assert state["metadata"]["record_type"] == "instrument_description"
