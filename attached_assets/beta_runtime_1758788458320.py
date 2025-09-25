# app/beta_runtime.py  (lives in app/, imported in aids_anal.py as: from app.beta_runtime import ...)
from __future__ import annotations
from typing import Dict, List, Union
import os, json

from app.utils.vectorize import token_set_from_answers, build_vocab_from_backend, vectorize_tokens, norm_token
from app.utils.idf_utils import compute_idf_map
from app.utils.case_boosting import load_cases_from_db, build_case_matrix_from_cases, cosine_sim, boost_from_cases
# >>> use YOUR scoring API:
from app.utils.scoring import compute_scores, normalize_scores

APP_DIR  = os.path.dirname(os.path.abspath(__file__))          # .../app
DB_PATH  = os.environ.get("FP_DB",        os.path.join(APP_DIR, "freshpath_deficiency_backend.json"))
IRON_DB  = os.environ.get("FP_IRON_DB",   os.path.join(APP_DIR, "iron_database.json"))
ZINC_DB  = os.environ.get("FP_ZINC_DB",   os.path.join(APP_DIR, "zinc_database.json"))
IRON_LR  = os.environ.get("FP_IRON_LR",   os.path.join(APP_DIR, "iron_lr.cleaned.json"))
ZINC_LR  = os.environ.get("FP_ZINC_LR",   os.path.join(APP_DIR, "zinc_lr.cleaned.json"))
NUTRIENTS = [s.strip() for s in os.environ.get("FP_NUTRIENTS", "Iron,Zinc").split(",") if s.strip()]

# Optional external factors. If you have real files for these, load them; otherwise keep empty.
SPECIFICITY_FACTORS: Dict[str, float] = {}
SUPPRESSION_INDEX: Dict[str, List[Dict[str, Union[str, float]]]] = {}

def _load_db(path: str, allowed: List[str]) -> List[dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = []
    for d in data:
        if d.get("Deficiency") not in allowed:
            continue
        d["Weighted Conditions"]    = {norm_token(k): float(v) for k, v in (d.get("Weighted Conditions")    or {}).items()}
        d["Suppression Conditions"] = {norm_token(k): float(v) for k, v in (d.get("Suppression Conditions") or {}).items()}
        d["Cross Weights"]          = {norm_token(k): float(v) for k, v in (d.get("Cross Weights")          or {}).items()}
        out.append(d)
    return out

def _load_lr(path: str) -> dict:
    """
    Tolerant LR loader.
    Accepts:
      - {"token": 2.1, ...}
      - {"token": {"lr_pos": 2.1, "lr_neg": 0.4, ...}, ...}
      - [{"feature":"token","lr_pos":2.1,"lr_neg":0.4}, ...]
    Returns: {normalized_token: {"lr_pos": float, "lr_neg": float}}
    """
    def _to_float(x):
        try: return float(x)
        except Exception: return None

    def _clamp(x, lo=0.01, hi=20.0):
        return max(lo, min(hi, x))

    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        return {}

    items = []
    if isinstance(raw, dict):
        items = list(raw.items())
    elif isinstance(raw, list):
        items = [(
            r.get("feature") or r.get("token") or r.get("name") or r.get("key"),
            r
        ) for r in raw if isinstance(r, dict)]
    else:
        return {}

    clean = {}
    for k, v in items:
        key = norm_token(k) if k is not None else ""
        if not key:
            continue
        lp, ln = None, 1.0
        if isinstance(v, dict):
            lp = _to_float(v.get("lr_pos") or v.get("LR+") or v.get("lr+") or v.get("pos") or v.get("positive") or v.get("lr"))
            ln = _to_float(v.get("lr_neg") or v.get("LR-") or v.get("lr-") or v.get("neg") or v.get("negative")) or 1.0
        else:
            lp = _to_float(v)
        if lp is None:
            continue
        clean[key] = {"lr_pos": _clamp(lp), "lr_neg": _clamp(ln)}
    return clean

# --- Startup: load DB, vocab, IDF, LRs, case matrices
DEFS  = _load_db(DB_PATH, NUTRIENTS)
VOCAB = build_vocab_from_backend(DEFS)
IDF   = compute_idf_map(DEFS)

LR_MAPS = {"Iron": _load_lr(IRON_LR), "Zinc": _load_lr(ZINC_LR)}

CASE_MATS = {}
for name in NUTRIENTS:
    case_json = IRON_DB if name == "Iron" else ZINC_DB
    cases = load_cases_from_db(case_json, name)
    CASE_MATS[name] = build_case_matrix_from_cases(cases, VOCAB, IDF)

def _apply_lr_update(base_score: float, matched_keys: List[str], lr_map: Dict[str, dict]) -> float:
    """Simple LR update layered on top of your compute_scores result (monotonic odds transform)."""
    if base_score <= 0:
        return 0.0
    odds = base_score / (1.0 + base_score)
    for k in matched_keys:
        v = lr_map.get(k)
        if v and "lr_pos" in v and v["lr_pos"] > 0:
            odds *= float(v["lr_pos"])
    prob = odds / (1.0 + odds)
    return float(prob * 10.0)

def score_iron_zinc(answers: Dict[str, Union[str, list]], top_k: int = 2) -> List[dict]:
    # 1) Expand answers into tokens + user vector for case similarity
    feats = token_set_from_answers(answers)
    user_vec = vectorize_tokens(feats, VOCAB, idf=IDF, tfidf=True)

    # 2) Use YOUR scorer across both deficiencies at once
    raw_scores = compute_scores(
        user_answers=answers,
        deficiencies=DEFS,
        idf_map=IDF,
        specificity_factors=SPECIFICITY_FACTORS,
        suppression_index=SUPPRESSION_INDEX,
    )
    # raw_scores items look like: {'name', 'score', 'matched_risks', 'Weighted Conditions', ...}

    results = []
    for entry in raw_scores:
        name = entry["name"]
        base_score = float(entry.get("score", 0.0))
        matched = list(entry.get("matched_risks") or [])

        # 3) LR update (if map exists)
        lr_map = LR_MAPS.get(name) or {}
        after_lr = _apply_lr_update(base_score, matched, lr_map) if lr_map else base_score

        # 4) Case boosting
        sims = cosine_sim(user_vec, CASE_MATS.get(name))
        boost = boost_from_cases(sims) if sims is not None else 1.0

        final = after_lr * boost

        # 5) Merge back into entry without losing your fields
        out = dict(entry)
        out.update({
            "after_lr": after_lr,
            "boost": boost,
            "final_score": final,
            "top_sim": float(sims.max()) if sims is not None and sims.size else 0.0,
        })
        results.append(out)

    # 6) (Optional) normalize to likelihood bands using your helper
    try:
        results = normalize_scores(results)
    except Exception:
        # if your normalize uses different assumptions, keep raw
        pass

    results.sort(key=lambda r: r.get("final_score", r.get("score", 0.0)), reverse=True)
    return results[:top_k]

def beta_health() -> dict:
    return {
        "nutrients": [d["Deficiency"] for d in DEFS],
        "vocab_size": len(VOCAB),
        "case_counts": {k: int(v.shape[0]) for k, v in CASE_MATS.items()},
        "lr_keys": {k: len(v) for k, v in LR_MAPS.items()},
    }
