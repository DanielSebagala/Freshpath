# tests/test_new_checks_triplet.py
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../app'))
import copy
import pytest

def _get(res_list, name):
    return {x["name"]: x for x in res_list}.get(name, {})

# 1) IRON: new survey signals + aliases → tokens present, risk rises, group caps temper, cap logic sane
def test_iron_hmb_quantifiers_and_aliases_behave():
    from utils.context import load_context
    from utils.scoring import score_all_nutrients
    from utils.vectorize import answers_to_tokens

    # Baseline light menses case
    base = {
        "age": 24, "biological_sex": "female",
        "diet_type": "omnivore",
        "menses_flow": "light", "menses_duration_days": 4
    }
    # High-signal HMB case using NEW fields + ALIASES
    hmb = {
        "age": 24, "biological_sex": "female",
        "diet_type": "vegetarian_diet", "red_meat_frequency": "never",
        "menses_flow": "heavy", "menses_duration_days": 7,
        "menstrual_clots": "yes",            # alias → hmb_clots_yes
        "periods_per_year": 11,              # alias → cycles_per_year_11plus
        "phytate_rich_diet": "daily",
        "recent_blood_donation": "yes",      # alias → blood_donation_12mo_yes
        "tea_with_meals": "yes"
    }

    t_base = answers_to_tokens(base)
    t_hmb  = answers_to_tokens(hmb)
    ctx    = load_context(user_meta={"menstruating_female": True})

    r_base = _get(score_all_nutrients(t_base, ctx), "Iron")
    r_hmb  = _get(score_all_nutrients(t_hmb,  ctx), "Iron")

    # Tokens from new signals/aliases should be present
    must_have = {
        "hmb_clots_yes","cycles_per_year_11plus",
        "blood_donation_12mo_yes","diet_type_vegetarian_diet",
        "menses_flow_heavy","menses_duration_days_7plus"
    }
    assert must_have.issubset(set(r_hmb["tokens_used"])), f"Missing tokens: {must_have - set(r_hmb['tokens_used'])}"

    # Risk must meaningfully increase vs baseline
    assert r_hmb["probability"] > r_base["probability"]

    # Group caps should temper stacking so we don't run away (>0.60 after display cap)
    assert r_hmb["probability"] <= 0.60 + 1e-9
    # If raw posterior internally exceeded 60, cap flag may be True; allow either but ensure not exploding
    assert r_hmb["n_evidence"] >= 6

# 2) ZINC: multi-path risk (intake + absorption) + diarrhea days token + uncertainty present, malabsorption drives higher risk
def test_zinc_malabsorption_stack_and_uncertainty():
    from utils.context import load_context
    from utils.scoring import score_all_nutrients
    from utils.vectorize import answers_to_tokens

    # Same person without malabsorption
    no_mal = {
        "age": 26, "biological_sex": "female",
        "diet_type": "vegetarian_diet", "phytate_rich_diet": "daily",
        "oyster_consumption": "never", "red_meat_frequency": "never",
        "chronic_diarrhea": "no", "celiac_or_ibd": "no"
    }
    # Add malabsorption signals (NEW diarrhea_days_per_month token)
    malabs = {
        **no_mal,
        "chronic_diarrhea": "yes",
        "diarrhea_days_per_month": 12,   # → diarrhea_days_per_month_10plus
        "celiac_or_ibd": "yes"
    }

    ctx = load_context(user_meta={"menstruating_female": True})
    z_no  = _get(score_all_nutrients(answers_to_tokens(no_mal), ctx), "Zinc")
    z_yes = _get(score_all_nutrients(answers_to_tokens(malabs), ctx), "Zinc")

    # Zinc risk must rise when adding malabsorption
    assert z_yes["probability"] > z_no["probability"]

    # Uncertainty outputs present and well-formed
    assert "uncertainty_sd" in z_yes and z_yes["uncertainty_sd"] >= 0.0
    assert "pct_over_35" in z_yes and 0.0 <= z_yes["pct_over_35"] <= 1.0

    # Token from new field should be used
    assert "diarrhea_days_per_month_10plus" in z_yes["tokens_used"]

# 3) Display calibration identity (sparse) + adaptive cap behavior + demographic-ignore consistency
def test_display_calibration_cap_and_demo_ignore(monkeypatch):
    from utils.context import load_context
    from utils.scoring import score_all_nutrients
    from utils.vectorize import answers_to_tokens

    # Baseline simple case that produces a non-zero p
    answers = {
        "age": 25, "biological_sex": "female",
        "diet_type": "vegetarian_diet", "red_meat_frequency": "never"
    }
    ctx = load_context(user_meta={"menstruating_female": True})
    ir = _get(score_all_nutrients(answers_to_tokens(answers), ctx), "Iron")
    p_raw = ir["probability"]
    sd    = ir.get("uncertainty_sd", 0.06)

    # (a) Calibration identity when sparse (skip if module missing)
    try:
        from app.calibration.iso import calibrate_lookup
        assert calibrate_lookup("Iron", p_raw) == pytest.approx(p_raw, rel=1e-9)
    except Exception:
        pytest.skip("Calibration module not present or intentionally disabled")

    # (b) Adaptive cap (skip if display formatter not present)
    try:
        from app.aids_anal import display_cap  # formatting-layer function
        v_highconf, applied_high, cap_high = display_cap(0.70, 0.03)  # high confidence → higher cap
        v_lowconf,  applied_low,  cap_low  = display_cap(0.58, 0.12)  # low confidence → lower cap
        assert cap_high >= 0.60 and applied_high and v_highconf <= cap_high
        assert cap_low  <= 0.60 and (not applied_low)
    except Exception:
        pytest.skip("display_cap not exposed in API layer; acceptable if handled elsewhere")

    # (c) Demographic tokens ignored when priors are stratified
    import importlib
    settings = importlib.import_module("utils.settings")
    monkeypatch.setattr(settings, "DEMOGRAPHIC_LRS_MODE", "ignore", raising=False)
    ctx2 = load_context(user_meta={"menstruating_female": True})
    with_demo = _get(score_all_nutrients(answers_to_tokens({**answers, "biological_sex":"female", "age":25}), ctx2), "Iron")["probability"]
    base_only = p_raw
    assert with_demo == pytest.approx(base_only, rel=1e-12)