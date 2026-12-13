from engine.classifier import LABELS, predict, train


def test_classifier_returns_one_valid_identity_and_three_probabilities():
    result = predict(0.5, 0.5)
    assert result["identity"] in LABELS
    assert set(result["probabilities"]) == set(LABELS)
    assert abs(sum(result["probabilities"].values()) - 1.0) < 1e-9


def test_training_is_deterministic():
    assert train() == train()


def test_classifier_rejects_out_of_range_inputs():
    try:
        predict(1.1, 0.5)
    except ValueError:
        pass
    else:
        raise AssertionError("Out-of-range classifier input was accepted.")


def test_probability_vector_conditions_continuous_glyph_parameters():
    morning = predict(0.05, 0.10)
    evening = predict(0.95, 0.90)
    for result in (morning, evening):
        params = result["glyph_parameters"]
        assert 0.92 <= params["stroke_scale"] <= 1.12
        assert 0.94 <= params["width_scale"] <= 1.06
        assert 0.0 <= params["slant_tangent"] <= 0.12
    assert morning["glyph_parameters"] != evening["glyph_parameters"]


def test_training_corpus_has_a_stable_hash():
    first = predict(0.5, 0.5)
    second = predict(0.5, 0.5)
    assert first["training_data_sha256"] == second["training_data_sha256"]
    assert len(first["training_data_sha256"]) == 64
