import math


def temporal_h(tod: float, day_fraction: float) -> float:
    return (0.8 * tod + 0.5 * day_fraction) / 1.3


def test_temporal_parameter_is_bounded_for_valid_inputs():
    for tod in (0.0, 0.25, 0.5, 0.75, 1.0):
        for day in (0.0, 0.25, 0.5, 0.75, 1.0):
            h = temporal_h(tod, day)
            assert 0.0 <= h <= 1.0


def test_temporal_parameter_matches_declared_formula():
    assert math.isclose(temporal_h(0.5, 0.5), 0.5)
    assert math.isclose(temporal_h(1.0, 1.0), 1.0)
