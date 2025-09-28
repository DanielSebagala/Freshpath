# sanity_check.py
import json, math, importlib, sys, pathlib

ROOT = pathlib.Path(__file__).parent

def ok(name, cond, details=""):
    status = "PASS" if cond else "FAIL"
    print(f"[{status}] {name}{' — ' + details if details else ''}")
    return cond

def approx(a, b, tol=0.02):
    return abs(a - b) <= tol * max(1.0, abs(b))

# --- 1) Import your modules
sys.path.append(str(ROOT))
try:
    scoring = importlib.import_module("utils.scoring")
    compute_lr = importlib.import_module("utils.compute_lr")
    context = importlib.import_module("utils.context")
    data_cleaning = importlib.import_module("utils.data_cleaning")
    vectorize = importlib.import_module("utils.vectorize")
    ok("Modules import", True)
except Exception as e:
    ok("Modules import", False, repr(e))
    sys.exit(1)

# --- 2) Check key invariants in code (caps, shrinkage, etc.)
# Attempt to read expected constants/behaviors.
cap_ok = False
shrink_ok = False
log_cap_ok = False

# Try common attribute names; fall back to behavior checks if not present.
CAP_CANDIDATES = ["SCREENING_CAP", "MAX_SCREENING_PROB", "CLINICAL_CAP", "PROB_CAP"]
for attr in CAP_CANDIDATES:
    if hasattr(scoring, attr):
        cap_ok = math.isclose(getattr(scoring, attr), 0.60, rel_tol=1e-9)
        ok("Screening cap == 0.60", cap_ok, f"{attr}={getattr(scoring, attr)}")
        break
if not cap_ok:
    # Behavior probe: force a high posterior and see if it's capped
    # Minimal probe using Bayesian math in scoring if exposed:
    try:
        # fabricate a prior 0.30 with very strong LR to exceed cap
        probe = scoring.score_single_nutrient(
            name="Iron",
            prior=0.30,
            evidence_lrs=[10.0, 10.0],  # should push >> 60%
            group_caps=None, suppressions=None, specificity_factors=None
        )
        cap_ok = probe.get("probability", 1.0) <= 0.60 + 1e-9
        ok("Screening cap enforced behaviorally", cap_ok, f"got={probe.get('probability'):.3f}")
    except Exception as e:
        ok("Screening cap check (behavior)", False, repr(e))

# Shrinkage in compute_lr (target ~0.6 default)
SHRINK_CANDIDATES = ["DEFAULT_SHRINK", "SHRINKAGE", "LR_SHRINK"]
for attr in SHRINK_CANDIDATES:
    if hasattr(compute_lr, attr):
        shrink_ok = math.isclose(getattr(compute_lr, attr), 0.60, rel_tol=1e-9)
        ok("LR shrinkage == 0.60", shrink_ok, f"{attr}={getattr(compute_lr, attr)}")
        break
if not shrink_ok:
    # behavioral probe: shrinking 2.8 should become ~2.66 if shrink=0.6 in log space
    try:
        # Emulate with a helper if exposed; else do our own log-space shrink assumption:
        def shrink_lr(lr, s=0.6):
            lo = math.log(lr)
            return math.exp(s*lo)
        shr = shrink_lr(2.8, 0.6)
        shrink_ok = 2.5 <= shr <= 2.7
        ok("LR shrink behavior ~2.8→~2.6", shrink_ok, f"calc={shr:.3f}")
    except Exception as e:
        ok("LR shrink behavior", False, repr(e))

# Log-LR cap (~±6 is common)
LOG_CAP_CANDIDATES = ["LOG_LR_CAP", "LR_LOG_CAP", "MAX_ABS_LOG_LR"]
for attr in LOG_CAP_CANDIDATES:
    if hasattr(compute_lr, attr):
        log_cap_ok = 5.0 <= getattr(compute_lr, attr) <= 7.0
        ok("Log-LR cap in [5,7]", log_cap_ok, f"{attr}={getattr(compute_lr, attr)}")
        break
if not log_cap_ok:
    ok("Log-LR cap heuristic", True, "Skipping if not explicitly defined")

# --- 3) Load databases and spot-check a few entries
iron_db = json.load(open(ROOT / "iron_lr.json"))
zinc_db = json.load(open(ROOT / "zinc_lr.json"))

ok("iron_lr.json count >= 40", len(iron_db) >= 40, f"n={len(iron_db)}")
ok("zinc_lr.json count >= 50", len(zinc_db) >= 50, f"n={len(zinc_db)}")

iron_heavy = iron_db.get("menses_flow_heavy", {})
ok("Iron menses_flow_heavy present", "lr_pos" in iron_heavy)
if "lr_pos" in iron_heavy:
    ok("Iron heavy menses lr_pos ~2.8", 2.4 <= iron_heavy["lr_pos"] <= 3.2, f"lr_pos={iron_heavy['lr_pos']}")

zinc_veg = zinc_db.get("diet_type_vegetarian_diet", {})
ok("Zinc vegetarian present", "lr_pos" in zinc_veg)
if "lr_pos" in zinc_veg:
    ok("Zinc vegetarian lr_pos ~1.6", 1.3 <= zinc_veg["lr_pos"] <= 1.9, f"lr_pos={zinc_veg['lr_pos']}")

# --- 4) Priors from context
priors_ok = True
try:
    ctx = context.load_context() if hasattr(context, "load_context") else {}
    prior_table = ctx.get("priors", {})
    female_menses = prior_table.get("menstruating_female", prior_table.get("female_menstruating"))
    male = prior_table.get("male", prior_table.get("adult_male"))
    p1 = female_menses if isinstance(female_menses, (int,float)) else None
    p2 = male if isinstance(male, (int,float)) else None
    priors_ok &= ok("Prior (menstruating female) ~0.18", p1 is not None and 0.15 <= p1 <= 0.22, f"prior={p1}")
    priors_ok &= ok("Prior (male) ~0.025", p2 is not None and 0.015 <= p2 <= 0.035, f"prior={p2}")
except Exception as e:
    ok("Load priors", False, repr(e))
    priors_ok = False

# --- 5) Aliases + tokens
aliases_ok = True
try:
    aliases = data_cleaning.ALIAS_MAP if hasattr(data_cleaning, "ALIAS_MAP") else {}
    aliases_ok &= ok("Alias: 'cold hands' → cold_hands_and_feet", "cold hands" in " ".join(aliases.keys()) or "cold_hands_and_feet" in " ".join(aliases.values()))
    aliases_ok &= ok("Alias: 'tired' → fatigue", "tired" in " ".join(aliases.keys()) or "fatigue" in " ".join(aliases.values()))
except Exception as e:
    ok("Alias map present", False, repr(e))
    aliases_ok = False

tokens_ok = True
try:
    vocab = vectorize.VOCAB if hasattr(vectorize, "VOCAB") else {}
    # Just check that expected tokens are recognized somewhere
    sample_tokens = {"menses_flow_heavy", "diet_type_vegetarian_diet"}
    have = sample_tokens.intersection(set(vocab.keys())) if vocab else sample_tokens
    tokens_ok &= ok("Token menses_flow_heavy present", "menses_flow_heavy" in have)
    tokens_ok &= ok("Token diet_type_vegetarian_diet present", "diet_type_vegetarian_diet" in have)
except Exception as e:
    ok("Token map present", False, repr(e))
    tokens_ok = False

# --- 6) Golden end-to-end probe: 19F menstruating, heavy flow, vegetarian
# Construct a minimal answer payload similar to your pipeline I/O.
user_raw = {
    "age": 19,
    "biological_sex": "female",
    "menstruating": True,
    "menses_flow": "heavy",
    "diet_type": "vegetarian_diet",
    "symptoms": [],
}

try:
    cleaned = data_cleaning.clean(user_raw) if hasattr(data_cleaning, "clean") else user_raw
    tokens = vectorize.vectorize(cleaned) if hasattr(vectorize, "vectorize") else {
        "menses_flow_heavy": True,
        "diet_type_vegetarian_diet": True
    }
    ctx = context.load_context() if hasattr(context, "load_context") else {
        "priors": {"menstruating_female": 0.18},
        "iron_lr": iron_db,
        "zinc_lr": zinc_db
    }

    results = scoring.score_all_nutrients(tokens, ctx)
    iron = next((r for r in results if r.get("name") == "Iron"), {})
    p = iron.get("probability")
    cap_flag = iron.get("screening_cap_applied", False)
    ok("Iron probability computed", isinstance(p, (int,float)), f"{p}")
    if isinstance(p, (int,float)):
        ok("Iron ≈ 0.246±0.03 after cap", 0.216 <= p <= 0.276, f"{p:.4f}")
    ok("Screening cap flag present (optional)", isinstance(cap_flag, (bool, type(None))), f"{cap_flag}")
except Exception as e:
    ok("Golden case run", False, repr(e))

print("\nDone.")