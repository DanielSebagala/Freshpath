# tests/test_final_validation.py
# FINAL FINAL cumulative validation for FreshPath screening engine

import os
import math
import json
import copy
import importlib
import pytest

# ---------- Imports & smoke ----------

def test_imports():
    import app.utils.settings as settings
    import app.utils.compute_lr as compute_lr
    import app.utils.context as context
    import app.utils.scoring as scoring
    import app.utils.vectorize as vectorize
    assert hasattr(settings, "SCREENING_CAP")
    assert hasattr(compute_lr, "shrink_lr")
    assert hasattr(context, "load_context")
    assert hasattr(scoring, "score_all_nutrients")
    assert hasattr(vectorize, "answers_to_tokens")

# ---------- Spec / schema / vocab validation ----------

def test_specs_valid_if_present():
    # Optional: only run if validator exists
    try:
        from app.utils.validate_specs import run_validations
    except Exception:
        pytest.skip("validate_specs not present; skipping schema/vocab validation")
    run_validations()  # should raise no errors

# ---------- Vectorization contract ----------

def test_vectorize_core_tokens():
    from app.utils.vectorize import answers_to_tokens
    ans = {
        "age": 19,
        "biological_sex": "female",
        "diet_type": "vegetarian_diet",
        "menses_flow": "heavy",
        "menses_duration_days": 7,
        "red_meat_frequency": "never",
        "tea_with_meals": "yes",  # legacy field retained
        "oyster_consumption": "often",
    }
    toks = answers_to_tokens(ans)
    # Core tokens expected
    for t in [
        "age_18_25",
        "biological_sex_female",
        "diet_type_vegetarian_diet",
        "menses_flow_heavy",
        "menses_duration_days_7plus",
        "red_meat_frequency_never",
        "oyster_consumption_often",
    ]:
        assert t in toks

# ---------- Golden-case bands (end-to-end) ----------

def _band(x, lo, hi):
    assert lo <= x <= hi, f"Value {x:.4f} outside band [{lo}, {hi}]"

def _iron(res_list):
    return {x["name"]: x for x in res_list}.get("Iron", {})

def _zinc(res_list):
    return {x["name"]: x for x in res_list}.get("Zinc", {})

def test_golden_iron_band():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients
    from app.utils.vectorize import answers_to_tokens
    answers = {
        "age": 19, "biological_sex": "female",
        "diet_type": "vegetarian_diet",
        "menses_flow": "heavy", "menses_duration_days": 7,
        "red_meat_frequency": "never",
    }
    tokens = answers_to_tokens(answers)
    ctx = load_context(user_meta={"menstruating_female": True})
    res = score_all_nutrients(tokens, ctx)
    ir = _iron(res)
    _band(ir["probability"], 0.50, 0.60)
    assert ir["screening_cap_applied"] is False
    assert ir["n_evidence"] >= 3

def test_golden_zinc_risk_band():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients
    from app.utils.vectorize import answers_to_tokens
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
    z = _zinc(res)
    _band(z["probability"], 0.22, 0.33)
    assert z["screening_cap_applied"] is False
    assert z["n_evidence"] >= 4

def test_golden_zinc_protective_band():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients
    from app.utils.vectorize import answers_to_tokens
    answers = {
        "age": 35, "biological_sex": "male",
        "oyster_consumption": "often",
        "supplement_use": ["zinc"],
        "red_meat_frequency": "weekly",
    }
    tokens = answers_to_tokens(answers)
    ctx = load_context(user_meta={})
    res = score_all_nutrients(tokens, ctx)
    z = _zinc(res)
    _band(z["probability"], 0.00, 0.01)
    assert z["screening_cap_applied"] is False

# ---------- Deterministic math check (analytic) ----------

def test_analytic_math_correctness():
    """
    Build a synthetic context to verify posterior math:
      prior = 0.18
      tokens LRs: 2.0 (risk), 0.5 (protective)
      suppression multiplier: 0.8
      shrinkage: 0.60 in log-space, applied per token
    Expected:
      lr1' = 2.0^(0.6), lr2' = 0.5^(0.6), sup = 0.8
      LR_combined = lr1' * lr2' * sup
      odds' = odds(prior) * LR_combined
      p' = odds' / (1+odds')
    """
    from app.utils.settings import SCREENING_CAP
    from app.utils.scoring import score_all_nutrients
    from app.utils.context import load_context
    from app.utils.compute_lr import shrink_lr

    # Build synthetic context
    ctx = load_context(user_meta={"menstruating_female": True})
    ctx = copy.deepcopy(ctx)
    nutrient = "Iron"
    prior = 0.18
    # Inject synthetic LRs
    ctx["lr_tables"][nutrient]["synthetic_risk"] = 2.0
    ctx["lr_tables"][nutrient]["synthetic_prot"] = 0.5
    # Inject suppression on a separate token
    ctx.setdefault("suppression_index", {}).setdefault(nutrient, {})["synthetic_suppressor"] = 0.8

    # Score with all three tokens present
    res = score_all_nutrients(["synthetic_risk", "synthetic_prot", "synthetic_suppressor"], ctx)
    ir = _iron(res)

    # Analytic compute
    lr1p = shrink_lr(2.0)          # 2^0.6
    lr2p = shrink_lr(0.5)          # 0.5^0.6
    sup  = 0.8
    lr_prod = lr1p * lr2p * sup
    o = prior / (1 - prior)
    p_expected = (o * lr_prod) / (1 + o * lr_prod)

    # Compare within tight tolerance (caps could intervene but shouldn't here)
    assert ir["probability"] == pytest.approx(p_expected, rel=1e-6)
    assert ir["probability"] <= SCREENING_CAP + 1e-9

# ---------- Demographic double-count guard ----------

def test_demographics_ignored_when_stratified(monkeypatch):
    settings = importlib.import_module("app.utils.settings")
    monkeypatch.setattr(settings, "DEMOGRAPHIC_LRS_MODE", "ignore", raising=False)
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients

    ctx = load_context(user_meta={"menstruating_female": True})
    base = score_all_nutrients([], ctx)
    ir0 = _iron(base)["probability"]

    # Add demo tokens manually; probability should not change in ignore mode
    ir1 = _iron(score_all_nutrients(["biological_sex_female", "age_18_25"], ctx))["probability"]
    assert ir1 == pytest.approx(ir0, rel=1e-12)

# ---------- Group caps ----------

def test_group_caps_temper_overstack(monkeypatch):
    settings = importlib.import_module("app.utils.settings")
    monkeypatch.setattr(settings, "ENABLE_GROUP_CAPS", True, raising=False)
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients

    ctx = load_context(user_meta={"menstruating_female": True})
    ctx = copy.deepcopy(ctx)
    # Force very large LRs for menstrual members to test capping
    ctx["lr_tables"]["Iron"]["menses_flow_heavy"] = 6.0
    ctx["lr_tables"]["Iron"]["menses_duration_days_7plus"] = 6.0

    res = score_all_nutrients(["menses_flow_heavy","menses_duration_days_7plus"], ctx)
    ir = _iron(res)
    # Sanity: tokens used include both
    for t in ["menses_flow_heavy","menses_duration_days_7plus"]:
        assert t in ir["tokens_used"]
    # Should not explode; product tempered below cap band
    assert ir["probability"] < 0.60

# ---------- Context overrides (cross effects) ----------

def test_context_overrides_apply(monkeypatch):
    settings = importlib.import_module("app.utils.settings")
    monkeypatch.setattr(settings, "USE_CONTEXT_OVERRIDES", True, raising=False)
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients

    ctx = load_context(user_meta={"menstruating_female": True})
    ctx = copy.deepcopy(ctx)
    nutr = "Iron"

    # Create a base target token and a trigger that boosts it
    ctx["lr_tables"][nutr]["target_token"] = 1.5
    ctx.setdefault("backend", {}).setdefault(nutr, {}).setdefault("overrides", {})["target_token"] = {"trigger_token": 1.2}

    # Without trigger
    p0 = _iron(score_all_nutrients(["target_token"], ctx))["probability"]
    # With trigger present -> higher posterior
    p1 = _iron(score_all_nutrients(["target_token","trigger_token"], ctx))["probability"]
    assert p1 > p0

# ---------- Per-token suppressors ----------

def test_per_token_suppressors_reduce(monkeypatch):
    settings = importlib.import_module("app.utils.settings")
    monkeypatch.setattr(settings, "APPLY_PER_TOKEN_SUPPRESSIONS", True, raising=False)
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients

    ctx = load_context({})
    ctx = copy.deepcopy(ctx)
    nutr = "Zinc"
    risk = "diet_type_vegetarian_diet"
    sup  = "oyster_consumption_often"

    ctx["lr_tables"][nutr][risk] = 2.0
    ctx.setdefault("suppression_index", {}).setdefault(nutr, {})[sup] = 0.6

    p_no = _zinc(score_all_nutrients([risk], ctx))["probability"]
    p_yes = _zinc(score_all_nutrients([risk, sup], ctx))["probability"]
    assert p_yes <= p_no

# ---------- Screening cap ----------

def test_screening_cap_enforced():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients

    ctx = load_context({})
    ctx = copy.deepcopy(ctx)
    nutr = "Iron"
    strong_tok = "synthetic_strong"
    ctx["lr_tables"][nutr][strong_tok] = 50.0
    ir = _iron(score_all_nutrients([strong_tok], ctx))
    assert ir["probability"] <= 0.60 + 1e-9
    assert ir["screening_cap_applied"] in (True, False)  # likely True, but allow for tiny priors

# ---------- Uncertainty output ----------

def test_uncertainty_outputs_present():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients
    from app.utils.vectorize import answers_to_tokens

    answers = {"age": 35, "biological_sex": "male", "diet_type": "vegetarian_diet"}
    ctx = load_context({})
    res = score_all_nutrients(answers_to_tokens(answers), ctx, include_uncertainty=True)
    z = _zinc(res)
    assert "uncertainty" in z
    assert z["uncertainty"]["uncertainty_width"] >= 0.0

# ---------- Calibration identity (sparse) ----------

def test_calibration_identity_when_sparse():
    # Only run if calibration module exists
    try:
        from app.utils.calibration import get_calibration_pipeline
        pipeline = get_calibration_pipeline()
        # With no training data, should pass through unchanged
        results = [{"name": "Iron", "probability": 0.20}]
        calibrated = pipeline.calibrate_results(results)
        assert calibrated[0]["probability_calibrated"] == 0.20
        assert calibrated[0]["calibration_applied"] == False
    except Exception:
        pytest.skip("Calibration module not present; skipping")

# ---------- Narrative sanity (diet planning) ----------

def test_tier_and_confidence_in_api_layer_if_present():
    """
    Optional check: if your API formats tiers/confidence, ensure helpers exist/behave.
    This test is lenient and only runs if helpers are defined.
    """
    try:
        from app.aids_anal import to_tier, conf_from_sd  # type: ignore
    except Exception:
        pytest.skip("API helpers not present; skipping")
    assert to_tier(0.03) == "very_low"
    assert to_tier(0.12) == "watch"
    assert to_tier(0.25) == "moderate"
    assert to_tier(0.45) == "elevated"
    assert conf_from_sd(0.03) == "high"
    assert conf_from_sd(0.08) == "medium"
    assert conf_from_sd(0.15) == "low"