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
