# app/utils/context.py
from __future__ import annotations

import os
import json
from typing import Dict, Any, List, Optional, Tuple

# IMPORTANT: these helpers must match your vectorize normalizer exactly
try:
    from app.utils.vectorize import norm_token, build_vocab_from_backend
except Exception:
    # fallback if running outside the package layout
    from utils.vectorize import norm_token, build_vocab_from_backend

try:
    from app.utils.idf_utils import compute_idf_map
except Exception:
    # fallback name if your idf utils are flat
    from idf_utils import compute_idf_map

try:
    from app.utils.case_boosting import load_cases_from_db, build_case_matrix_from_cases
except Exception:
    # in case case_boosting is flat
    from case_boosting import load_cases_from_db, build_case_matrix_from_cases


# ------------------------- Priors -------------------------
PREVALENCE_PRIORS: Dict[str, float] = {
    # Realistic population-based priors
    "iron_male": 0.025,  # 2.5% for males
    "iron_female_menstruating": 0.15,  # 15% for menstruating females
    "iron_female_postmenopausal": 0.05,  # 5% for postmenopausal females
    "zinc": 0.03,  # 3% for well-nourished North American adults
    "b12":  0.05,
    "d":    0.20,
    "mag":  0.08,
    "_default": 0.10,
}


def get_prevalence_prior(nutrient: str, user_demo: dict | None = None) -> float:
    """
    Returns a realistic stratified prior based on nutrient, sex, age, and menstrual status.
    Uses evidence-based population prevalence rates for screening accuracy.
    """
    nutrient_lower = (nutrient or "").lower()
    
    # Iron requires sex and menstrual status stratification
    if nutrient_lower == "iron" and user_demo:
        sex = (user_demo.get("sex") or "").lower()
        age = user_demo.get("age", "")
        
        if sex == "male":
            p = PREVALENCE_PRIORS["iron_male"]  # 2.5%
        elif sex == "female":
            # Determine if postmenopausal based on age
            if age in ["55–64", "65+"]:
                p = PREVALENCE_PRIORS["iron_female_postmenopausal"]  # 5%
            else:
                p = PREVALENCE_PRIORS["iron_female_menstruating"]  # 15%
        else:
            # Default to menstruating female rate for unknown sex
            p = PREVALENCE_PRIORS["iron_female_menstruating"]  
    
    # Zinc uses consistent low rate for well-nourished populations
    elif nutrient_lower == "zinc":
        p = PREVALENCE_PRIORS["zinc"]  # 3%
    
    # Other nutrients use their specific rates
    else:
        p = PREVALENCE_PRIORS.get(nutrient_lower, PREVALENCE_PRIORS["_default"])
    
    # Ensure within stable Bayesian bounds
    return max(0.01, min(0.49, float(p)))


# --------------------- Path utilities ---------------------
def _default_paths(app_root: str) -> Dict[str, str]:
    """
    Default file locations (relative to backend/app/).
    """
    return {
        "DB_PATH":          os.path.join(app_root, "freshpath_deficiency_backend.json"),
        "IRON_DB":          os.path.join(app_root, "iron_database.json"),
        "ZINC_DB":          os.path.join(app_root, "zinc_database.json"),
        # Prefer cleaned if present (we will MERGE with raw below):
        "IRON_LR":          os.path.join(app_root, "iron_lr.cleaned.json"),
        "ZINC_LR":          os.path.join(app_root, "zinc_lr.cleaned.json"),
        # Optional:
        "SPECIFICITY_JSON": os.path.join(app_root, "specificity.json"),
        "SUPPRESSION_JSON": os.path.join(app_root, "suppression.json"),
    }


def _maybe_load_json(path: str, default):
    try:
        if path and os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"[context] Failed to load JSON {path}: {e}")
    return default


def _pick_existing(*cands: str) -> str:
    for p in cands:
        if p and os.path.isfile(p):
            return p
    # fall back to the last candidate string (even if missing), for debug prints
    return cands[-1] if cands else ""


# ----------------------- Lint helper -----------------------
def lint_backend(def_entries: list, *, strict: bool = False) -> None:
    """
    Warn (or raise) if Cross Weights reference tokens not present
    in that nutrient's Weighted Conditions.
    """
    for d in def_entries:
        name = d.get("Deficiency", "?")
        wc = set((d.get("Weighted Conditions") or {}).keys())
        for pair in (d.get("Cross Weights") or {}):
            if "|" not in pair:
                msg = f"[lint:{name}] cross-weight key missing '|': {pair}"
                if strict: raise ValueError(msg)
                print(msg)
                continue
            a, b = pair.split("|", 1)
            if a not in wc or b not in wc:
                msg = f"[lint:{name}] cross-weight refs unknown token(s): {pair}"
                if strict: raise ValueError(msg)
                print(msg)


# ------------------- Backend loader -------------------
def _normalize_condition_map(raw: dict | None) -> Dict[str, float]:
    out: Dict[str, float] = {}
    for k, v in (raw or {}).items():
        try:
            out[norm_token(k)] = float(v)
        except Exception:
            # if bad value, skip silently
            pass
    return out


def load_backend(db_path: str, allowed: List[str]) -> List[dict]:
    """
    Load backend JSON and normalize keys we depend on.
    """
    data = _maybe_load_json(db_path, []) or []
    out: List[dict] = []
    allowed_set = {a if isinstance(a, str) else str(a) for a in allowed}
    # Normalize allowed to base capitalization used in DB
    allowed_norm = {a.lower(): a for a in allowed_set}

    for d in data:
        name_raw = d.get("Deficiency")
        if not name_raw:
            continue
        if (name_raw not in allowed_set) and (name_raw.lower() not in allowed_norm):
            continue

        wc = _normalize_condition_map(d.get("Weighted Conditions"))
        # Merge both spellings for suppressions
        sup_raw = {}
        sup_raw.update(d.get("Suppression Conditions") or {})
        sup_raw.update(d.get("Suppressive Conditions") or {})
        sup = _normalize_condition_map(sup_raw)

        # Cross weights/amplifiers can be floats; normalize their keys, but keep pairs as "a|b"
        xw = {}
        for k, v in (d.get("Cross Weights") or {}).items():
            if "|" in k:
                a, b = k.split("|", 1)
                key = f"{norm_token(a)}|{norm_token(b)}"
            else:
                key = norm_token(k)
            try:
                xw[key] = float(v)
            except Exception:
                pass

        xa = {}
        for k, v in (d.get("Cross Amplifiers") or {}).items():
            if "|" in k:
                a, b = k.split("|", 1)
                key = f"{norm_token(a)}|{norm_token(b)}"
            else:
                key = norm_token(k)
            try:
                xa[key] = float(v)
            except Exception:
                pass

        d2 = dict(d)
        d2["Deficiency"] = name_raw if name_raw in allowed_set else allowed_norm.get(name_raw.lower(), name_raw)
        d2["Weighted Conditions"] = wc
        d2["Suppression Conditions"] = sup
        d2["Cross Weights"] = xw
        d2["Cross Amplifiers"] = xa
        out.append(d2)

    return out


# ------------------ LR parse & merge ------------------
def _parse_lr_obj(obj: dict | list | None) -> Dict[str, Dict[str, float]]:
    """
    Tolerant LR parser.
    Accepts:
      - {"token": 2.1, ...}
      - {"token": {"lr_pos":2.1, "lr_neg":0.4, ...}, ...}
      - [{"feature":"token","lr_pos":2.1,"lr_neg":0.4}, ...]
    Returns a normalized map: { token: {"lr_pos": float, "lr_neg": float} }
    """
    out: Dict[str, Dict[str, float]] = {}
    if not obj:
        return out

    def add(kk: str, lp, ln):
        if not kk:
            return
        try:
            lpv = float(lp)
        except Exception:
            lpv = 1.0
        try:
            lnv = float(ln)
        except Exception:
            lnv = 1.0
        out[norm_token(kk)] = {"lr_pos": max(1e-9, lpv), "lr_neg": max(1e-9, lnv)}

    # Dict form
    if isinstance(obj, dict):
        for k, v in obj.items():
            kk = norm_token(k)
            if isinstance(v, dict):
                lp = v.get("lr_pos", v.get("LR+", v.get("lr", 1.0)))
                ln = v.get("lr_neg", v.get("LR-", 1.0))
                add(kk, lp, ln)
            else:
                add(kk, v, 1.0)
        return out

    # List-of-dicts form
    if isinstance(obj, list):
        for item in obj:
            if not isinstance(item, dict):  # skip junk
                continue
            kk = norm_token(item.get("feature") or item.get("token") or item.get("name") or item.get("key"))
            lp = item.get("lr_pos") or item.get("LR+") or item.get("lr") or item.get("pos") or 1.0
            ln = item.get("lr_neg") or item.get("LR-") or item.get("neg") or 1.0
            add(kk, lp, ln)
        return out

    return out


def _load_lr_merged(primary_path: str, *, basename: str, app_root: str, proj_root: str, config_dir: str) -> Dict[str, Dict[str, float]]:
    """
    Load the 'primary' LR file (usually cleaned), then merge in any missing keys
    from the RAW file (basename.json) found in app_root, proj_root, or config_dir.
    Cleaned values win on conflicts; raw only fills gaps.
    Keys are normalized with norm_token.
    """
    merged: Dict[str, Dict[str, float]] = _parse_lr_obj(_maybe_load_json(primary_path, {}) or {})

    raw_candidates = [
        os.path.join(app_root,  f"{basename}.json"),
        os.path.join(proj_root, f"{basename}.json"),
        os.path.join(config_dir, f"{basename}.json"),
    ]
    prim_abs = os.path.abspath(primary_path) if primary_path else ""
    for p in raw_candidates:
        try:
            if p and os.path.isfile(p) and os.path.abspath(p) != prim_abs:
                extra = _parse_lr_obj(_maybe_load_json(p, {}) or {})
                for k, v in extra.items():
                    merged.setdefault(k, v)
        except Exception as e:
            print(f"[context] Failed merging LR raw {p}: {e}")
            pass
    return merged


# ---------------------- Builder ----------------------
def build_context(
    *,
    app_root: str,
    nutrients: List[str] = ("Iron", "Zinc"),
    paths: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Build runtime context: normalized backend, vocab+IDF, LR maps,
    case matrices (as DataFrames), labels, and legacy aliases.
    """
    import pandas as pd  # local import to avoid hard dep at import time

    # Layout helpers
    paths = paths or _default_paths(app_root)
    proj_root  = os.path.dirname(app_root)
    config_dir = os.path.join(proj_root, "config")

    # ---- Locate backend + DBs
    db_path  = _pick_existing(
        paths.get("DB_PATH"),
        os.path.join(app_root,  "freshpath_deficiency_backend.json"),
        os.path.join(proj_root, "freshpath_deficiency_backend.json"),
    )
    iron_db  = _pick_existing(
        paths.get("IRON_DB"),
        os.path.join(app_root,  "iron_database.json"),
        os.path.join(proj_root, "iron_database.json"),
        os.path.join(config_dir, "iron_database.json"),
    )
    zinc_db  = _pick_existing(
        paths.get("ZINC_DB"),
        os.path.join(app_root,  "zinc_database.json"),
        os.path.join(proj_root, "zinc_database.json"),
        os.path.join(config_dir, "zinc_database.json"),
    )

    # ---- Prefer cleaned LR if present, but MERGE with raw automatically
    iron_lr_primary = _pick_existing(
        paths.get("IRON_LR"),
        os.path.join(app_root,  "iron_lr.cleaned.json"),
        os.path.join(proj_root, "iron_lr.cleaned.json"),
        os.path.join(config_dir, "iron_lr.cleaned.json"),
        # final fallback to raw if no cleaned exists anywhere:
        os.path.join(app_root,  "iron_lr.json"),
        os.path.join(proj_root, "iron_lr.json"),
        os.path.join(config_dir, "iron_lr.json"),
    )
    zinc_lr_primary = _pick_existing(
        paths.get("ZINC_LR"),
        os.path.join(app_root,  "zinc_lr.cleaned.json"),
        os.path.join(proj_root, "zinc_lr.cleaned.json"),
        os.path.join(config_dir, "zinc_lr.cleaned.json"),
        os.path.join(app_root,  "zinc_lr.json"),
        os.path.join(proj_root, "zinc_lr.json"),
        os.path.join(config_dir, "zinc_lr.json"),
    )

    spec_json = _pick_existing(
        paths.get("SPECIFICITY_JSON", ""),
        os.path.join(app_root,  "specificity.json"),
        os.path.join(proj_root, "specificity.json"),
        os.path.join(config_dir, "specificity.json"),
    )
    sup_json  = _pick_existing(
        paths.get("SUPPRESSION_JSON", ""),
        os.path.join(app_root,  "suppression.json"),
        os.path.join(proj_root, "suppression.json"),
        os.path.join(config_dir, "suppression.json"),
        os.path.join(app_root,  "suppression_index.json"),
        os.path.join(proj_root, "suppression_index.json"),
        os.path.join(config_dir, "suppression_index.json"),
    )

    # ---- Backend + vocab + IDF
    backend_defs = load_backend(db_path, allowed=list(nutrients))
    # Optional lint (non-fatal):
    # lint_backend(backend_defs, strict=False)

    vocab = build_vocab_from_backend(backend_defs)
    idf   = compute_idf_map(backend_defs)

    # ---- LR maps (MERGED cleaned + raw), keys normalized
    iron_lr_map = _load_lr_merged(iron_lr_primary, basename="iron_lr",
                                  app_root=app_root, proj_root=proj_root, config_dir=config_dir)
    zinc_lr_map = _load_lr_merged(zinc_lr_primary, basename="zinc_lr",
                                  app_root=app_root, proj_root=proj_root, config_dir=config_dir)

    # ---- Case matrices from JSON DBs
    iron_cases = load_cases_from_db(iron_db, "iron")
    zinc_cases = load_cases_from_db(zinc_db, "zinc")

    iron_mat = build_case_matrix_from_cases(iron_cases, vocab, idf)
    zinc_mat = build_case_matrix_from_cases(zinc_cases, vocab, idf)

    iron_labels = [c["label"] for c in iron_cases] if iron_cases else []
    zinc_labels = [c["label"] for c in zinc_cases] if zinc_cases else []

    # ---- Case mats as DataFrames for old code
    sorted_features = sorted(vocab.keys())
    iron_df = pd.DataFrame(iron_mat, columns=sorted_features) if iron_mat is not None else pd.DataFrame()
    zinc_df = pd.DataFrame(zinc_mat, columns=sorted_features) if zinc_mat is not None else pd.DataFrame()

    # ---- Optional: specificity + suppression
    spec_data = _maybe_load_json(spec_json, {}) or {}
    sup_data  = _maybe_load_json(sup_json,  {}) or {}

    return {
        # Core data
        "deficiencies": backend_defs,
        "vocab": vocab,
        "idf_map": idf,

        # LR maps
        "lr_maps": {
            "Iron": iron_lr_map,
            "Zinc": zinc_lr_map,
        },

        # Case data
        "case_mats": {
            "Iron": iron_df,
            "Zinc": zinc_df,
        },
        "case_labels": {
            "Iron": iron_labels,
            "Zinc": zinc_labels,
        },

        # Optional extras
        "specificity_factors": spec_data,
        "suppression_index": sup_data,

        # Debug info
        "paths": {
            "db": db_path,
            "iron_db": iron_db,
            "zinc_db": zinc_db,
            "iron_lr": iron_lr_primary,
            "zinc_lr": zinc_lr_primary,
        },
    }


def ensure_context(**kwargs) -> Dict[str, Any]:
    """Alias for build_context with default app_root detection."""
    app_root = kwargs.get("app_root")
    if not app_root:
        # Try to detect from this file's location
        this_file = os.path.abspath(__file__)
        app_root = os.path.dirname(os.path.dirname(this_file))
    kwargs["app_root"] = app_root
    return build_context(**kwargs)