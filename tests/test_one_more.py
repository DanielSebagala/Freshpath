# tests/test_one_more.py
import copy
import pytest

def _iron(res):
    return {x["name"]: x for x in res}.get("Iron", {})

def test_order_invariance_and_absorption_overrides():
    from app.utils.context import load_context
    from app.utils.scoring import score_all_nutrients
    from app.utils.vectorize import answers_to_tokens

    # Base profile with non-heme emphasis (vegetarian) so absorption triggers matter
    base_answers = {
        "age": 26,
        "biological_sex": "female",
        "diet_type": "vegetarian_diet",
        "menses_flow": "light",
        "menses_duration_days": 4,
        "red_meat_frequency": "never",
    }
    tokens1 = answers_to_tokens(base_answers)
    tokens2 = list(reversed(tokens1))  # different order

    ctx = load_context(user_meta={"menstruating_female": True})

    # 1) ORDER INVARIANCE: probability must not change if token list order changes
    ir1 = _iron(score_all_nutrients(tokens1, ctx))
    ir2 = _iron(score_all_nutrients(tokens2, ctx))
    assert ir1["probability"] == pytest.approx(ir2["probability"], rel=1e-12)

    # 2) ABSORPTION OVERRIDES: tea reduces, vitamin C (supplement) increases
    # Inject backend overrides into a deep-copied context so we don't depend on repo state.
    ctx2 = copy.deepcopy(ctx)
    nutr = "Iron"

    # Ensure the target token exists in LR table (in case your table lacks it in tests)
    ctx2["lr_tables"].setdefault(nutr, {})
    ctx2["lr_tables"][nutr].setdefault("diet_type_vegetarian_diet", 1.5)

    # Add backend overrides:
    #  - tea_with_meals_yes  → multiply the vegetarian token by 0.90 (slight reduction)
    #  - supplement_vitamin_c → multiply by 1.10 (slight increase)
    backend = ctx2.setdefault("backend", {}).setdefault(nutr, {})
    overrides = backend.setdefault("overrides", {})
    overrides.setdefault("diet_type_vegetarian_diet", {})
    overrides["diet_type_vegetarian_diet"]["tea_with_meals_yes"] = 0.90
    overrides["diet_type_vegetarian_diet"]["supplement_vitamin_c"] = 1.10

    # Build three scenarios using the SAME base tokens:
    base_tokens = tokens1[:]  # vegetarian risk present, no tea or vitC
    tea_tokens  = tokens1[:] + ["tea_with_meals_yes"]
    vitc_tokens = tokens1[:] + ["supplement_vitamin_c"]

    p_base = _iron(score_all_nutrients(base_tokens, ctx2))["probability"]
    p_tea  = _iron(score_all_nutrients(tea_tokens,  ctx2))["probability"]
    p_vitc = _iron(score_all_nutrients(vitc_tokens, ctx2))["probability"]

    # Directional assertions:
    assert p_tea <= p_base, "Tea with meals should not INCREASE iron risk for non-heme-heavy diets"
    assert p_vitc >= p_base, "Vitamin C co-intake should not DECREASE iron risk when vegetarian token is present"

    # Small but real effect sizes (guard against no-op wiring):
    # Allow tiny tolerance; shrinkage + caps temper magnitudes.
    assert abs(p_base - p_tea)  >= 1e-4, "Tea override had no measurable effect"
    assert abs(p_vitc - p_base) >= 1e-4, "Vitamin C override had no measurable effect"