# scripts/repo_doctor.py
import os, re, json, importlib, sys, pathlib, traceback
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

FAILED = False
def fail(msg): 
    global FAILED
    FAILED = True
    print("❌", msg)

def ok(msg):
    print("✅", msg)

def warn(msg):
    print("⚠️ ", msg)

# 1) filename drift / duplicates
def check_filenames():
    bad = []
    seen = {}
    for dirpath, _, files in os.walk(ROOT):
        for f in files:
            fname = f.lower()
            if " " in f or "(" in f or ")" in f:
                bad.append(os.path.join(dirpath, f))
            # dup name roots like zinc_lr (2).json
            root = re.sub(r"\s*\(\d+\)", "", os.path.splitext(fname)[0])
            seen.setdefault((os.path.dirname(os.path.join(dirpath, fname)), root), 0)
            seen[(os.path.dirname(os.path.join(dirpath, fname)), root)] += 1
    dups = [k for k,v in seen.items() if v>1]
    if bad: fail(f"Bad filenames (spaces/parentheses): {bad[:10]}")
    else: ok("No filename drift (spaces/parentheses)")
    if dups: fail(f"Duplicate-named siblings (rename): {dups[:10]}")
    else: ok("No duplicate sibling files like '(2).json'")

# 2) settings sanity
def check_settings():
    try:
        s = importlib.import_module("app.utils.settings")
        assert 0.4 <= s.DEFAULT_LR_SHRINK <= 0.8
        assert 5.0 <= s.LOG_LR_CAP <= 8.0
        assert 0.5 <= s.SCREENING_CAP <= 0.7
        ok("Settings sane (shrink/caps)")
    except Exception:
        fail("Settings sanity failed:\n"+traceback.format_exc())

# 3) JSON spec sanity + demographics neutralization
def load_json(path):
    # Try relative to app/ directory first, then current dir
    app_path = ROOT / "app" / path
    if app_path.exists():
        return json.load(open(app_path, "r", encoding="utf-8"))
    elif os.path.exists(path):
        return json.load(open(path, "r", encoding="utf-8"))
    else:
        return {}

def check_jsons():
    from app.utils.settings import IRON_LR_PATH, ZINC_LR_PATH, SUPPRESSION_PATH, DEMOGRAPHIC_LRS_MODE
    for name, path in [("iron_lr", IRON_LR_PATH), ("zinc_lr", ZINC_LR_PATH)]:
        data = load_json(path)
        if not data:
            fail(f"{name} missing or empty at {path}")
            continue
        badshape = [k for k,v in data.items() if not (isinstance(v,(int,float)) or isinstance(v,dict))]
        if badshape: fail(f"{name}: bad shapes for {badshape[:10]}")
        # demographics neutral when stratified
        if DEMOGRAPHIC_LRS_MODE == "ignore":
            demo = [k for k in data if k.startswith(("biological_sex_","age_")) and data[k] not in (1,1.0,{"lr_pos":1.0,"lr_neg":1.0})]
            if demo: fail(f"{name}: demographic LRs present under ignore-mode: {demo[:10]}")
    sup = load_json(SUPPRESSION_PATH)
    if not isinstance(sup, dict):
        fail("suppression_index.json not a dict at top level")
    else:
        ok("JSON specs load")

# 4) token contract (JSON keys must be plausible tokens)
ALLOWED_PREFIXES = (
    "age_","biological_sex_","menses_","hmb_","cycles_per_year_",
    "diet_type_","phytate_rich_diet_","oyster_consumption_","red_meat_frequency_",
    "tea_with_meals_","coffee_with_meals_","vit_c_pairing_","cast_iron_use_",
    "celiac_or_ibd_","chronic_diarrhea_","ppi_","blood_donation_","gi_bleed_",
    "supplement_","iron_with_vitc","diarrhea_days_per_month_","fortified_cereal_",
    "heme_sources_","legumes_portion_","ibd_active_"
)

def plausible_token(k):
    return any(k.startswith(p) for p in ALLOWED_PREFIXES)

def check_token_contract():
    from app.utils.settings import IRON_LR_PATH, ZINC_LR_PATH, SUPPRESSION_PATH
    issues = []
    for name, path in [("iron_lr", IRON_LR_PATH), ("zinc_lr", ZINC_LR_PATH)]:
        data = load_json(path)
        bad = [k for k in data.keys() if not plausible_token(k)]
        if bad: issues.append((name, bad[:25]))
    sup = load_json(SUPPRESSION_PATH)
    for nutr, d in (sup or {}).items():
        if not isinstance(d, dict): continue
        bad = [k for k in d if not plausible_token(k)]
        if bad: issues.append((f"suppression[{nutr}]", bad[:25]))
    if issues:
        fail("Token contract issues:\n  " + "\n  ".join(f"{n}: {b}" for n,b in issues))
    else:
        ok("Token contract OK for LR + suppressions")

# 5) suppressions refer to known tokens
def check_suppressions_ref():
    from app.utils.settings import IRON_LR_PATH, ZINC_LR_PATH, SUPPRESSION_PATH
    iron = load_json(IRON_LR_PATH)
    zinc = load_json(ZINC_LR_PATH)
    sup = load_json(SUPPRESSION_PATH)
    for nutr, d in (sup or {}).items():
        lr = iron if nutr.lower()=="iron" else zinc
        miss = [k for k in d.keys() if k not in lr]
        if miss:
            warn(f"Suppressions for {nutr} reference tokens not in LR table (may be OK if modeled only as suppressor): {miss[:15]}")
        else:
            ok(f"Suppressions reference existing tokens for {nutr}")

# 6) run golden tests quickly (import + call functions)  
def check_golden():
    try:
        # Change to app directory to run tests with correct file paths
        import os
        orig_dir = os.getcwd()
        try:
            os.chdir(ROOT / "app")
            from app.utils.context import load_context
            from app.utils.scoring import score_all_nutrients
            from app.utils.vectorize import answers_to_tokens
            # Iron high pattern
            a1 = {"age":19,"biological_sex":"female","diet_type":"vegetarian_diet","menses_flow":"heavy","menses_duration_days":7,"red_meat_frequency":"never"}
            r1 = {x["name"]:x for x in score_all_nutrients(answers_to_tokens(a1), load_context({"menstruating_female":True}))}
            p1 = r1["Iron"]["probability"]
            if not (0.50 <= p1 <= 0.60): fail(f"Iron golden band off: {p1:.3f}")
            else: ok(f"Iron golden band OK: {p1:.3f}")
            # Zinc risk pattern
            a2 = {"age":28,"biological_sex":"female","diet_type":"vegetarian_diet","phytate_rich_diet":"daily","chronic_diarrhea":"yes","oyster_consumption":"never","red_meat_frequency":"never"}
            r2 = {x["name"]:x for x in score_all_nutrients(answers_to_tokens(a2), load_context({"menstruating_female":True}))}
            p2 = r2["Zinc"]["probability"]
            if not (0.22 <= p2 <= 0.33): fail(f"Zinc risk band off: {p2:.3f}")
            else: ok(f"Zinc risk band OK: {p2:.3f}")
        finally:
            os.chdir(orig_dir)
    except Exception:
        fail("Golden tests crashed:\n"+traceback.format_exc())

if __name__ == "__main__":
    print("🔎 FreshPath Repo Doctor\n"+"="*30)
    check_filenames()
    check_settings()
    check_jsons()
    check_token_contract()
    check_suppressions_ref()
    check_golden()
    print("="*30)
    if FAILED:
        sys.exit(1)
    print("🎉 All checks passed.")