from engine.classifier import STATE_ORDER, gaussian_hour, solar_mlp, solar_features, blend_parameters

def test_six_state_models_return_normalized_vectors():
    for result in (gaussian_hour(18.5), solar_mlp(347,20+19/60)):
        assert result["chosen_state"] in STATE_ORDER
        assert tuple(result["probabilities"]) == STATE_ORDER
        assert abs(sum(result["probabilities"].values())-1.0)<1e-9
        assert set(result["blended_parameters"]) == {"weight","slant","sun_terminal","spacing"}

def test_solar_feature_contract_and_seed():
    assert len(solar_features(347,20+19/60)) == 4
    result=solar_mlp(347,20+19/60)
    assert result["model_id"]=="solar_mlp_4x16x6_v1"
    assert result["metadata"]["seed"]==42
    assert result["chosen_state"] in ("NOX","VESPER")

def test_gaussian_centres_and_validation():
    assert gaussian_hour(23)["chosen_state"]=="NOX"
    try: gaussian_hour(24)
    except ValueError: pass
    else: raise AssertionError("hour=24 must be rejected")
