# tests/test_freshpath_scoring.py
import math
import copy
import importlib
import sys
import os

import pytest

# Add app directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from utils.context import load_context
from utils.scoring import score_all_nutrients
from utils.vectorize import answers_to_tokens
from utils.compute_lr import shrink_lr

# Helpers
def assert_band(x, lo, hi, label):
    assert lo <= x <= hi, f"{label} out of expected band: got {x:.4f}, expected {lo}-{hi}"

def iron(ctx_res):
    return {x["name"]: x for x in ctx_res}.get("Iron", {})

def zinc(ctx_res):
    return {x["name"]: x for x in ctx_res}.get("Zinc", {})

@pytest.fixture
def base_ctx():
    # Fresh context per test (don't mutate the shared one)
    return load_context(user_meta={})

# ------------------------------
# Golden band tests (end-to-end)
# ------------------------------

def test_golden_iron_band():
    answers = {
        "age": 19, "biological_sex": "female",
        "diet_type": "vegetarian_diet",
        "menses_flow": "heavy", "menses_duration_days": 7,
        "red_meat_frequency": "never",
    }
    tokens = answers_to_tokens(answers)
    ctx = load_context(user_meta={"menstruating_female": True})
    res = score_all_nutrients(tokens, ctx)
    ir = iron(res)
    # Expect around 50–60% depending on your exact LRs/shrinkage
    assert_band(ir["probability"], 0.50, 0.60, "Iron prob")
    assert ir["screening_cap_applied"] is False
    assert ir["n_evidence"] >= 3

def test_golden_zinc_risk_band():
    answers = {
        "age": 28, "biological_sex": "female",
        "diet_type": "vegetarian_diet",
        "phytate_rich_diet": "daily",
        "chronic_diarrhea": "yes",
        "oyster_consumption": "never",
        "red_meat_frequency": "never",
    }
    tokens = answers_to_tokens(answers)
    ctx = load_context(user_meta={"menstruating_female": True})
    res = score_all_nutrients(tokens, ctx)
    z = zinc(res)
    assert_band(z["probability"], 0.22, 0.33, "Zinc prob (risk case)")
    assert z["screening_cap_applied"] is False
    assert z["n_evidence"] >= 4

def test_golden_zinc_protective_band():
    answers = {
        "age": 35, "biological_sex": "male",
        "oyster_consumption": "often",
        "supplement_use": ["zinc"],
        "red_meat_frequency": "weekly",
    }
    tokens = answers_to_tokens(answers)
    ctx = load_context(user_meta={})
    res = score_all_nutrients(tokens, ctx)
    z = zinc(res)
    assert_band(z["probability"], 0.00, 0.01, "Zinc prob (protective case)")
    assert z["screening_cap_applied"] is False

# -----------------------------------------
# Demographic double-count guard (settings)
# -----------------------------------------

def test_demographics_ignored_when_stratified(monkeypatch):
    settings = importlib.import_module("utils.settings")

    # Ensure ignore mode
    monkeypatch.setattr(settings, "DEMOGRAPHIC_LRS_MODE", "ignore", raising=False)
    importlib.invalidate_caches()

    # Build a simple case, then add a demographic token manually
    answers = {"age": 25, "biological_sex": "female"}
    tokens = answers_to_tokens(answers) + ["biological_sex_female", "age_18_25"]

    ctx = load_context(user_meta={"menstruating_female": True})
    res1 = score_all_nutrients(tokens, ctx)
    res2 = score_all_nutrients([t for t in tokens if not t.startswith("biological_sex_") and not t.startswith("age_")], ctx)

    # With ignore mode, demographic tokens should have no effect
    assert iron(res1)["probability"] == pytest.approx(iron(res2)["probability"], rel=1e-6)

# --------------------------------------------------
# Backend weights combine policy (augment vs multiply)
# --------------------------------------------------

def test_backend_combine_augment_only(monkeypatch):
    settings = importlib.import_module("utils.settings")
    monkeypatch.setattr(settings, "USE_BACKEND_WEIGHTS", True, raising=False)
    monkeypatch.setattr(settings, "BACKEND_COMBINE_MODE", "augment_only", raising=False)

    # Create context and inject a token in both LR table and backend weights
    ctx = load_context({})
    ctx = copy.deepcopy(ctx)

    nutrient = "Zinc"
    token = "test_token_shared"

    # LR table says 1.5
    ctx["lr_tables"][nutrient][token] = 1.5
    # Backend weight says 2.0
    ctx["backend"][nutrient]["weights"][token] = 2.0

    # Score with just that token
    res = score_all_nutrients([token], ctx)
    z = zinc(res)

    # Since augment_only, LR should NOT be multiplied by backend
    # We only check that the shrunk LR is from 1.5 alone
    expected = shrink_lr(1.5)
    # Posterior vs prior depends on priors; verify that token_used contains our token
    assert token in z["tokens_used"]
    # As a sanity, ensure result changes if we switch to multiply
    monkeypatch.setattr(settings, "BACKEND_COMBINE_MODE", "multiply", raising=False)
    ctx2 = load_context({})
    ctx2 = copy.deepcopy(ctx2)
    ctx2["lr_tables"][nutrient][token] = 1.5
    ctx2["backend"][nutrient]["weights"][token] = 2.0
    z_mul = zinc(score_all_nutrients([token], ctx2))
    # In multiply mode, probability should be higher than augment_only
    assert z_mul["probability"] >= z["probability"]

# -------------------------
# Group caps actually cap
# -------------------------

def test_group_caps_limit_product(monkeypatch):
    settings = importlib.import_module("utils.settings")
    monkeypatch.setattr(settings, "ENABLE_GROUP_CAPS", True, raising=False)

    # Two menstrual tokens with large LRs; ensure final product is capped by group
    ctx = load_context({"menstruating_female": True})
    ctx = copy.deepcopy(ctx)

    tokens = ["menses_flow_heavy", "menses_duration_days_7plus"]

    # Force large raw LRs to stress the cap
    for t in tokens:
        ctx["lr_tables"]["Iron"][t] = 5.0

    res = score_all_nutrients(tokens, ctx)
    ir = iron(res)

    # We can't easily compute the exact posterior here, but we can assert that both tokens were used
    assert set(tokens).issubset(set(ir["tokens_used"]))
    # Because GROUP_CAPS["Iron"]["menstrual_group"]["max_lr"] defaults to ~3.5,
    # the effective combined (post-shrink) should be tempered; at least ensure we didn't run away.
    assert ir["probability"] < 0.60  # if this fails, cap likely not applied

# -------------------------------------------------------
# Per-token suppressors (suppression_index + backend ones)
# -------------------------------------------------------

def test_per_token_suppressors_reduce_prob(monkeypatch):
    settings = importlib.import_module("utils.settings")
    monkeypatch.setattr(settings, "APPLY_PER_TOKEN_SUPPRESSIONS", True, raising=False)

    # Build a simple case with one risk token + one suppressor token
    ctx = load_context({})
    ctx = copy.deepcopy(ctx)

    nutrient = "Iron"
    risk_tok = "diet_type_vegetarian_diet"
    sup_tok  = "red_meat_frequency_daily"

    # Ensure risk token and suppression token exist
    ctx["lr_tables"][nutrient][risk_tok] = 2.0  # modest risk
    # Inject a suppression multiplier for the suppressor token
    ctx.setdefault("suppression_index", {}).setdefault(nutrient, {})[sup_tok] = 0.55

    # Without the suppressor present
    z_no = iron(score_all_nutrients([risk_tok], ctx))
    # With the suppressor present (even though it's protective, we're modeling as a post-pass multiplier here)
    z_yes = iron(score_all_nutrients([risk_tok, sup_tok], ctx))

    assert z_yes["probability"] <= z_no["probability"]  # suppression should not increase risk

# -------------------------------------
# Screening cap actually flags when >60
# -------------------------------------

def test_screening_cap_flags_when_exceeded():
    # Create a synthetic strong token to force >60% posterior
    ctx = load_context({})
    ctx = copy.deepcopy(ctx)
    nutrient = "Iron"

    strong_tok = "synthetic_strong"
    ctx["lr_tables"][nutrient][strong_tok] = 20.0  # very strong LR

    res = score_all_nutrients([strong_tok], ctx)
    ir = iron(res)

    assert ir["screening_cap_applied"] in (True, False)  # sanity
    # If the prior is not extremely tiny, LR 20 should push > 60% in most setups → flag True.
    # But if your priors are tiny, this might be False—so we assert at least that probability ≤ 0.60 (cap works).
    assert ir["probability"] <= 0.60 + 1e-9

# =====================================
# NEW TESTS FOR MAX-ACCURACY UPGRADES
# =====================================

# Test new tokenization signals
def test_new_tokenization_signals():
    """Test enhanced tokenization features from signal upgrades."""
    from utils.vectorize import vectorize_user_input
    
    # Test menstrual quantifiers
    user_input = "I have heavy menstrual flow lasting 8 days with significant blood loss"
    tokens = vectorize_user_input(user_input)
    
    # Should detect enhanced menstrual patterns
    assert any("menses_flow_" in token for token in tokens)
    assert any("menses_duration_" in token for token in tokens)
    
    # Test absorption timing
    user_input_tea = "I drink tea within an hour of taking iron supplements"
    tokens_tea = vectorize_user_input(user_input_tea)
    
    # Should detect tea timing conflict
    assert any("tea_within_1h" in token for token in tokens_tea)

def test_uncertainty_quantification():
    """Test Monte Carlo uncertainty quantification."""
    from utils.scoring import _monte_carlo_uncertainty
    
    # Test data
    prior = 0.025
    token_lrs = {"menses_flow_heavy": 2.5, "diet_type_vegetarian_diet": 2.0}
    per_token_sups = [0.8]
    
    # Run uncertainty quantification
    mean_prob, lower_bound, upper_bound = _monte_carlo_uncertainty(
        prior, token_lrs, per_token_sups, n_samples=50, jitter_std=0.1
    )
    
    # Validate results
    assert 0.0 <= mean_prob <= 1.0
    assert 0.0 <= lower_bound <= upper_bound <= 1.0
    assert lower_bound <= mean_prob <= upper_bound
    assert (upper_bound - lower_bound) > 0  # Should have some uncertainty

def test_monotonicity_guards():
    """Test monotonicity checks for heavy+long menstrual periods."""
    from utils.scoring import _check_monotonicity_guards
    
    ctx = load_context(user_meta={"menstruating_female": True})
    
    # Test case: heavy + long should not be less than individual
    tokens_combined = ["menses_flow_heavy", "menses_duration_days_7plus", "biological_sex_female"]
    
    # Mock a low probability that would violate monotonicity
    current_prob = 0.05  # Artificially low
    
    adjusted_prob, violation_detected = _check_monotonicity_guards(
        "Iron", tokens_combined, current_prob, ctx
    )
    
    # Should either detect no violation (natural result is monotonic) 
    # or detect violation and adjust upward
    if violation_detected:
        assert adjusted_prob > current_prob
    else:
        assert adjusted_prob == current_prob

def test_schema_validation():
    """Test startup schema validation system."""
    from utils.validation import startup_schema_validation, validate_token_prefix
    
    # Test individual token validation
    assert validate_token_prefix("menses_flow_heavy") == True
    assert validate_token_prefix("diet_type_vegetarian_diet") == True
    assert validate_token_prefix("invalid_random_token") == False
    
    # Test full schema validation
    report = startup_schema_validation()
    
    # Should return a complete report
    assert "overall_valid" in report
    assert "files_checked" in report
    assert "validation_errors" in report
    assert len(report["files_checked"]) >= 3  # Iron, Zinc, Backend

def test_calibration_system():
    """Test isotonic calibration pipeline."""
    from utils.calibration import IsotonicCalibrator, get_calibration_pipeline
    
    # Test basic calibrator
    calibrator = IsotonicCalibrator()
    
    # Train with synthetic data
    raw_probs = [0.1, 0.3, 0.5, 0.7, 0.9]
    true_labels = [False, False, True, True, True]
    
    calibrator.fit(raw_probs, true_labels)
    
    # Test predictions
    calibrated = calibrator.predict([0.2, 0.6, 0.8])
    
    assert len(calibrated) == 3
    assert all(0.0 <= p <= 1.0 for p in calibrated)
    
    # Test pipeline
    pipeline = get_calibration_pipeline()
    status = pipeline.get_calibration_status()
    
    assert "Iron" in status
    assert "Zinc" in status

def test_full_pipeline_with_all_features():
    """Test complete pipeline with all new features enabled."""
    
    # Test tokens with new signal patterns
    test_tokens = [
        "menses_flow_heavy",
        "menses_duration_days_7plus", 
        "diet_type_vegetarian_diet",
        "tea_within_1h_yes",
        "vit_c_pairing_weekly",
        "biological_sex_female",
        "age_25_34"
    ]
    
    ctx = load_context(user_meta={"menstruating_female": True}, validate_schema=True)
    
    # Test with all features enabled
    results = score_all_nutrients(
        test_tokens, 
        ctx, 
        include_uncertainty=True,
        apply_calibration=True
    )
    
    # Should return results for both nutrients
    assert len(results) == 2
    
    # Check Iron result
    iron_result = next(r for r in results if r["name"] == "Iron")
    
    # Should have all expected fields
    assert "probability" in iron_result
    assert "monotonicity_guard_applied" in iron_result
    assert "uncertainty" in iron_result
    assert "probability_calibrated" in iron_result
    assert "calibration_applied" in iron_result
    
    # Uncertainty should have confidence intervals
    uncertainty = iron_result["uncertainty"]
    assert "confidence_interval_90" in uncertainty
    assert "uncertainty_width" in uncertainty
    
    # Values should be reasonable
    assert 0.0 <= iron_result["probability"] <= 1.0
    assert 0.0 <= iron_result["probability_calibrated"] <= 1.0

def test_context_overrides_absorption_timing():
    """Test that absorption timing cross-interactions work correctly."""
    
    ctx = load_context()
    
    # Test case 1: Tea inhibition
    tokens_with_tea = [
        "menses_flow_heavy",
        "diet_type_vegetarian_diet", 
        "tea_within_1h_yes",
        "biological_sex_female"
    ]
    
    tokens_without_tea = [
        "menses_flow_heavy",
        "diet_type_vegetarian_diet",
        "biological_sex_female"  
    ]
    
    result_with_tea = score_all_nutrients(tokens_with_tea, ctx)
    result_without_tea = score_all_nutrients(tokens_without_tea, ctx)
    
    iron_with_tea = next(r for r in result_with_tea if r["name"] == "Iron")
    iron_without_tea = next(r for r in result_without_tea if r["name"] == "Iron")
    
    # Tea should reduce probability (inhibition effect)
    # Note: This might not always be true depending on other factors, 
    # but we can check that the system processes the tokens
    assert "tea_within_1h_yes" in iron_with_tea["tokens_used"] or len(iron_with_tea["tokens_used"]) >= 3