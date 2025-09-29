# app/utils/vectorize.py

import re
import numpy as np
from typing import Dict, Set, Iterable, Any, List, Optional

# --- legacy normalizer kept for completeness (unused below) ---
def _legacy_norm_token(s: str) -> str:
    s = s.strip().lower()
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", "_", s)
    s = s.replace("/", "_").replace("-", "_")
    s = re.sub(r"[()'']", "", s)
    s = re.sub(r"[^a-z0-9_|]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s

# --- canonical normalizer used everywhere ---
def norm_token(s: Any) -> str:
    if s is None:
        return ""
    s = str(s).strip().lower()
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", "_", s)
    s = s.replace("/", "_").replace("-", "_")
    s = re.sub(r"[()'']", "", s)
    s = re.sub(r"[^a-z0-9_|]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s

# --------- generic token helpers ----------
def token_set_from_answers(answers: Dict[str, object]) -> Set[str]:
    """Expand structured answers into category_value tokens."""
    feats: Set[str] = set()
    for cat, val in (answers or {}).items():
        cat_norm = norm_token(cat)
        if val is None:
            continue
        if isinstance(val, str):
            feats.add(f"{cat_norm}_{norm_token(val)}")
        elif isinstance(val, list):
            for item in val:
                feats.add(f"{cat_norm}_{norm_token(item)}")
        else:
            feats.add(f"{cat_norm}_{norm_token(val)}")
    return feats

def build_vocab_from_backend(def_entries: Iterable[dict]) -> Dict[str, int]:
    """Build a stable vocab index from all Weighted Conditions (Iron/Zinc for beta)."""
    feats: Set[str] = set()
    for d in def_entries:
        feats.update((d.get("Weighted Conditions") or {}).keys())
    return {feat: i for i, feat in enumerate(sorted(feats))}

def vectorize_tokens(tokens: Set[str], vocab: Dict[str, int], *, idf: Optional[Dict[str, float]] = None, tfidf: bool = False) -> np.ndarray:
    """Dense 1D vector from a token set using provided vocab. If tfidf=True, weight by idf."""
    vec = np.zeros(len(vocab), dtype=np.float32)
    if tfidf and idf is None:
        tfidf = False
    for t in tokens:
        j = vocab.get(t)
        if j is not None:
            vec[j] = idf.get(t, 1.0) if (tfidf and idf is not None) else 1.0
    return vec

# --- Back-compat shim: exposes old vectorize(answers, feature_columns) API ---
def vectorize(user_answers, feature_columns):
    """
    Return a pandas.Series of 0/1 aligned to feature_columns.
    Compatible with older code that expected vectorize(...).
    """
    import pandas as pd
    tokens = answers_to_tokens(user_answers)
    vocab = {name: i for i, name in enumerate(feature_columns)}
    arr = vectorize_tokens(set(tokens), vocab, tfidf=False, idf={})
    s = pd.Series(0, index=feature_columns, dtype=int)
    nz = np.nonzero(arr)[0]
    if nz.size:
        s.iloc[nz] = 1
    return s

# --------- bucket/yes-no/unit helpers ----------
def bucket_age(age: float | str | None) -> Optional[str]:
    """17 -> age_<18, '18-25' -> age_18_25, '30' -> age_26_35."""
    if age is None or age == "":
        return None
    try:
        a = float(age)
    except Exception:
        nums = re.findall(r"\d+", str(age))
        if not nums:
            return None
        a = float(nums[0])

    if a < 18:  return "age_<18"
    if a <= 25: return "age_18_25"
    if a <= 35: return "age_26_35"
    if a <= 50: return "age_36_50"
    if a <= 65: return "age_51_65"
    return "age_66_plus"

def bucket_bmi(height_cm: Optional[float], weight_kg: Optional[float]) -> Optional[str]:
    if not height_cm or not weight_kg:
        return None
    try:
        h_m = float(height_cm) / 100.0
        w = float(weight_kg)
        if h_m <= 0 or w <= 0:
            return None
        bmi = w / (h_m*h_m)
    except Exception:
        return None
    if bmi < 18.5:   return "bmi_underweight"
    if bmi < 25.0:   return "bmi_normal"
    if bmi < 30.0:   return "bmi_overweight"
    return "bmi_obese"

FREQ_MAP: Dict[str, int] = {
    "never": 0, "rarely": 1, "seldom": 1, "occasionally": 2, "sometimes": 2,
    "weekly": 3, "often": 3, "daily": 4, "always": 4, "everyday": 4
}

def bucket_freq(value: Any, prefix: str) -> List[str]:
    """Map many phrasings to one token like f'{prefix}_freq_daily'."""
    if value is None:
        return []
    s = norm_token(value)
    lvl = FREQ_MAP.get(s)
    if lvl is None:
        nums = re.findall(r"\d+", s)
        if nums:
            n = int(nums[0])
            if "per_day" in s or "a_day" in s or "daily" in s:
                lvl = 4 if n >= 1 else 3
            elif "per_week" in s or "a_week" in s or "weekly" in s:
                lvl = 3 if n >= 3 else 2
            else:
                lvl = 2
        else:
            return [f"{prefix}_freq_{s}"]
    names = ["never","rarely","occasionally","weekly","daily"]
    return [f"{prefix}_freq_{names[lvl]}"]

def yesno_token(val: Any, key: str) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip().lower()
    if s in ("yes","y","true","1"): return f"{key}_yes"
    if s in ("no","n","false","0"): return f"{key}_no"
    # allow 'current' for lactation/pregnancy style answers
    if s == "current": return f"{key}_current"
    return None

def inches_to_cm(ft: Optional[int], inch: Optional[int]) -> Optional[float]:
    if ft is None and inch is None: return None
    try:
        total_in = (float(ft or 0) * 12.0) + float(inch or 0)
        return round(total_in * 2.54, 1)
    except Exception:
        return None

def lbs_to_kg(lbs: Optional[float]) -> Optional[float]:
    try:
        return round(float(lbs) * 0.45359237, 1)
    except Exception:
        return None

# ------------- MAIN: survey answers -> token list -------------
def answers_to_tokens(answers: Dict[str, Any]) -> List[str]:
    """
    Converts questionnaire answers into normalized tokens used by the engine.
    Focuses on survey-only (no lab tokens for beta).
    """
    # Apply input normalization first
    from .data_cleaning import normalize_inputs
    ans = normalize_inputs(answers)
    
    tokens: List[str] = []

    # Age / sex / BMI
    age_tok = bucket_age(ans.get("age"))
    if age_tok: tokens.append(age_tok)

    sex = ans.get("biological_sex")
    if sex: tokens.append(f"biological_sex_{norm_token(sex)}")

    height_cm = ans.get("height_cm")
    weight_kg = ans.get("weight_kg")
    if height_cm is None and ans.get("height_ft") is not None:
        height_cm = inches_to_cm(ans.get("height_ft"), ans.get("height_in"))
    if weight_kg is None and ans.get("weight_lbs") is not None:
        weight_kg = lbs_to_kg(ans.get("weight_lbs"))
    bmi_tok = bucket_bmi(height_cm, weight_kg)
    if bmi_tok: tokens.append(bmi_tok)

    # ---- Diet pattern / frequencies ----
    if ans.get("diet_type"):
        vals = ans["diet_type"] if isinstance(ans["diet_type"], list) else [ans["diet_type"]]
        for v in vals:
            tokens.append(f"diet_type_{norm_token(v)}")

    # Key Iron/Zinc drivers (survey-only)
    if ans.get("phytate_rich_diet"):
        # daily/weekly/rarely/never → phytate_rich_diet_daily etc.
        tokens.append(f"phytate_rich_diet_{norm_token(ans['phytate_rich_diet'])}")

    if ans.get("oyster_consumption"):
        tokens.append(f"oyster_consumption_{norm_token(ans['oyster_consumption'])}")

    if ans.get("alcohol_use"):
        tokens.append(f"alcohol_use_{norm_token(ans['alcohol_use'])}")

    # Lactation can be yes/no/current in different UIs
    if ans.get("lactation") is not None:
        lt = yesno_token(ans.get("lactation"), "lactation")
        if lt: tokens.append(lt)

    # Chronic diarrhea (Zinc absorption)
    yn = yesno_token(ans.get("chronic_diarrhea"), "chronic_diarrhea")
    if yn: tokens.append(yn)

    # Red meat frequency
    if ans.get("red_meat_frequency"):
        tokens.append(f"red_meat_frequency_{norm_token(ans['red_meat_frequency'])}")

    # Tea with meals (inhibits iron absorption)
    if ans.get("tea_with_meals"):
        tokens.append(f"tea_with_meals_{norm_token(ans['tea_with_meals'])}")

    # PPI use (iron)
    if ans.get("ppi_use") is not None:
        yn = yesno_token(ans.get("ppi_use"), "ppi_use")
        if yn: tokens.append(yn)

    # Celiac/IBD (iron & zinc absorption)
    yn = yesno_token(ans.get("celiac_or_ibd"), "celiac_or_ibd")
    if yn: tokens.append(yn)

    # ---- Female-specific bleeding/pregnancy context ----
    if ans.get("menses_flow"):
        tokens.append(f"menses_flow_{norm_token(ans['menses_flow'])}")

    if ans.get("menses_duration_days"):
        raw = str(ans["menses_duration_days"]).strip().lower()
        try:
            d = int(re.findall(r"\d+", raw)[0])
            if d >= 7: tokens.append("menses_duration_days_7plus")
            else:      tokens.append("menses_duration_days_lt5")
        except Exception:
            tokens.append(f"menses_duration_days_{norm_token(raw)}")

    # Postpartum in last 12 months
    yn = yesno_token(ans.get("postpartum_12mo"), "postpartum_12mo")
    if yn: tokens.append(yn)

    # Pregnancy status (list or string) — MUST use 'pregnancy_status_*'
    if ans.get("pregnancy_status"):
        vals = ans["pregnancy_status"] if isinstance(ans["pregnancy_status"], list) else [ans["pregnancy_status"]]
        for v in vals:
            tokens.append(f"pregnancy_status_{norm_token(v)}")

    # Blood donation / GI bleed
    yn = yesno_token(ans.get("blood_donation_12mo"), "blood_donation_12mo")
    if yn: tokens.append(yn)
    yn = yesno_token(ans.get("gi_bleed_history"), "gi_bleed_history")
    if yn: tokens.append(yn)

    # ---- Lifestyle / general features (kept for completeness) ----
    if ans.get("fast_food_frequency"):
        tokens += bucket_freq(ans["fast_food_frequency"], "fast_food")

    if ans.get("sugar_per_day"):
        try:
            g = float(ans["sugar_per_day"])
            if g < 25: tokens.append("sugar_low")
            elif g <= 50: tokens.append("sugar_moderate")
            else: tokens.append("sugar_high")
        except Exception:
            tokens.append(f"sugar_{norm_token(ans['sugar_per_day'])}")

    if ans.get("water_intake_per_day"):
        try:
            w = float(ans["water_intake_per_day"])
            if w < 1.5:    tokens.append("water_low")
            elif w <= 3.0: tokens.append("water_moderate")
            else:          tokens.append("water_high")
        except Exception:
            tokens.append(f"water_{norm_token(ans['water_intake_per_day'])}")

    if ans.get("exercise_frequency"):
        tokens += bucket_freq(ans["exercise_frequency"], "exercise")

    if ans.get("supplement_use"):
        sups = ans["supplement_use"] if isinstance(ans["supplement_use"], list) else [ans["supplement_use"]]
        for s in sups:
            tokens.append(f"supplement_{norm_token(s)}")

    if ans.get("sitting_hours") is not None:
        try:
            h = float(ans["sitting_hours"])
            if h < 4:    tokens.append("sitting_low")
            elif h <= 8: tokens.append("sitting_medium")
            else:        tokens.append("sitting_high")
        except Exception:
            pass

    if ans.get("sleep_7h_frequency"):
        tokens += bucket_freq(ans["sleep_7h_frequency"], "sleep_7h")

    if ans.get("sleep_quality"):
        try:
            q = int(ans["sleep_quality"])
            q = max(1, min(q, 5))
            tokens.append(f"sleep_quality_{q}")
        except Exception:
            tokens.append(f"sleep_quality_{norm_token(ans['sleep_quality'])}")

    # Alcohol/tobacco *frequencies* (some UIs use frequency instead of categorical)
    if ans.get("alcohol_frequency"):
        tokens += bucket_freq(ans["alcohol_frequency"], "alcohol")
    if ans.get("tobacco_frequency"):
        tokens += bucket_freq(ans["tobacco_frequency"], "tobacco")

    if ans.get("stress_frequency"):
        tokens += bucket_freq(ans["stress_frequency"], "stress")

    if ans.get("checkup_frequency"):
        tokens += bucket_freq(ans["checkup_frequency"], "checkup")

    yn = yesno_token(ans.get("self_identified_overweight"), "self_overweight")
    if yn: tokens.append(yn)

    # Chronic diseases
    if ans.get("chronic_diseases"):
        cds = ans["chronic_diseases"] if isinstance(ans["chronic_diseases"], list) else [ans["chronic_diseases"]]
        for d in cds:
            tokens.append(f"chronic_{norm_token(d)}")

    # Symptoms (multi-select)
    if ans.get("physical_discomforts"):
        syms = ans["physical_discomforts"] if isinstance(ans["physical_discomforts"], list) else [ans["physical_discomforts"]]
        for s in syms:
            tokens.append(f"physical_discomforts_{norm_token(s)}")

    # Goals / food lists
    for k in ("goals", "favorite_foods", "cravings", "fruits_often", "vegetables_often"):
        if ans.get(k):
            items = ans[k] if isinstance(ans[k], list) else [ans[k]]
            for item in items:
                tokens.append(f"{k}_{norm_token(item)}")

    # --- New HIGH-SIGNAL items ---

    # Menstrual quantifiers (iron)
    peak_items = ans.get("hmb_peak_items_per_day")  # int
    if peak_items is not None:
        try:
            n = int(str(peak_items).strip())
            if n >= 6: tokens.append("hmb_peak_items_6plus")
            elif n >= 4: tokens.append("hmb_peak_items_4_5")
            else: tokens.append("hmb_peak_items_lt4")
        except: pass
    if yesno_token(ans.get("hmb_clots"), "hmb_clots"):
        tokens.append(yesno_token(ans.get("hmb_clots"), "hmb_clots"))
    if yesno_token(ans.get("hmb_flooding"), "hmb_flooding"):
        tokens.append(yesno_token(ans.get("hmb_flooding"), "hmb_flooding"))
    cyc = ans.get("cycles_per_year")
    if cyc is not None:
        try:
            c = int(str(cyc).strip())
            if c < 9: tokens.append("cycles_per_year_lt9")
            elif c < 11: tokens.append("cycles_per_year_9_10")
            else: tokens.append("cycles_per_year_11plus")
        except: pass

    # Diet details (iron/zinc)
    if ans.get("fortified_cereal_frequency"):
        tokens += bucket_freq(ans["fortified_cereal_frequency"], "fortified_cereal")
    if ans.get("heme_sources_frequency"):
        tokens += bucket_freq(ans["heme_sources_frequency"], "heme_sources")
    leg = ans.get("legumes_portion_cups_per_day")
    if leg is not None:
        try:
            cups = float(str(leg).strip())
            if cups >= 2: tokens.append("legumes_portion_2cups")
        except: pass

    # Absorption timing
    if yesno_token(ans.get("tea_within_1h_meals"), "tea_within_1h"):
        tokens.append(yesno_token(ans.get("tea_within_1h_meals"), "tea_within_1h"))
    if ans.get("vit_c_pairing_frequency"):
        tokens += bucket_freq(ans["vit_c_pairing_frequency"], "vit_c_pairing")
    if ans.get("cast_iron_use_frequency"):
        tokens += bucket_freq(ans["cast_iron_use_frequency"], "cast_iron_use")

    # GI & meds detail
    if ans.get("ppi_daily_weeks"):
        try:
            w = int(str(ans["ppi_daily_weeks"]).strip())
            if w >= 8: tokens.append("ppi_daily_8w_plus")
        except: pass
    dpm = ans.get("diarrhea_days_per_month")
    if dpm is not None:
        try:
            d = int(str(dpm).strip())
            if d >= 10: tokens.append("diarrhea_days_per_month_10plus")
        except: pass
    if yesno_token(ans.get("ibd_active"), "ibd_active"):
        tokens.append(yesno_token(ans.get("ibd_active"), "ibd_active"))

    # Blood loss & donation
    if yesno_token(ans.get("blood_donation_6mo"), "blood_donation_6mo"):
        tokens.append(yesno_token(ans.get("blood_donation_6mo"), "blood_donation_6mo"))
    if yesno_token(ans.get("gi_bleed_symptoms"), "gi_bleed_symptoms"):
        tokens.append(yesno_token(ans.get("gi_bleed_symptoms"), "gi_bleed_symptoms"))

    # Supplement adherence
    adh = ans.get("supplement_zinc_days_14")
    if adh is not None:
        try:
            d = int(str(adh).strip())
            if d >= 12: tokens.append("supplement_zinc_adherence_12plus_14")
        except: pass
    if yesno_token(ans.get("iron_with_vitc"), "iron_with_vitc"):
        tokens.append(yesno_token(ans.get("iron_with_vitc"), "iron_with_vitc"))
    
    # Additional coffee inhibitor mapping
    if ans.get("coffee_with_meals"):
        tokens.append(f"coffee_with_meals_{norm_token(ans['coffee_with_meals'])}")

    return [t for t in tokens if t]