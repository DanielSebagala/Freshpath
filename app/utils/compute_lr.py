# app/utils/compute_lr.py

from __future__ import annotations
import math
from typing import Dict, Any, Iterable, Tuple, List, Set, Optional
from utils.vectorize import norm_token  # fallback if flat

# Optional: group caps here (or do them in scoring.py—pick one place)
CORRELATED_GROUPS = {
    "iron": {
        "menstrual": {
            "features": [
                "menses_flow_heavy", "menses_duration_days_7plus",
                "postpartum_12mo_yes", "pregnancy_status_current"
            ],
            "max_log_lr": 1.1
        },
        "diet": {
            "features": [
                "diet_type_vegetarian_diet", "red_meat_frequency_never",
                "tea_with_meals_daily", "tea_with_meals_weekly"
            ],
            "max_log_lr": 1.0
        },
    },
    "zinc": {
        "malabsorption": {
            "features": [
                "celiac_or_ibd_yes", "chronic_diarrhea_yes", "bariatric_surgery_yes"
            ],
            "max_log_lr": 1.1
        },
        "diet": {
            "features": [
                "diet_type_vegetarian_diet", "phytate_rich_diet_daily",
                "red_meat_frequency_never"
            ],
            "max_log_lr": 1.0
        },
        "alcohol_preg": {
            "features": ["alcohol_use_heavy", "pregnancy_status_current"],
            "max_log_lr": 0.8
        }
    }
}

def _get_lr_value(v: Any) -> float:
    if isinstance(v, dict):
        return float(v.get("lr_pos", v.get("lr", 1.0)))
    return float(v)

def _estimate_lr_confidence_interval(lr: float, sensitivity: Optional[float] = None, specificity: Optional[float] = None) -> Tuple[float, float]:
    """
    Estimate confidence interval for LR based on sensitivity/specificity.
    Returns (lower_bound, upper_bound). Wider CI indicates higher uncertainty.
    """
    # Simple heuristic: use sensitivity/specificity to estimate sample size and CI width
    if sensitivity is None or specificity is None:
        # Default uncertainty for missing data
        ci_width = max(0.5, abs(lr - 1.0) * 0.3)  # 30% relative uncertainty
        return (max(0.1, lr - ci_width), lr + ci_width)
    
    # Estimate effective sample size from precision of sens/spec
    # Higher precision (closer to 0.5) suggests larger sample size
    sens_precision = 1.0 - abs(sensitivity - 0.5) * 2  # 0=perfect, 1=worst
    spec_precision = 1.0 - abs(specificity - 0.5) * 2
    avg_precision = (sens_precision + spec_precision) / 2
    
    # Convert precision to CI width (inverse relationship)
    # High precision = narrow CI, low precision = wide CI
    base_width = max(0.2, avg_precision * 0.8)  # 20%-80% range
    ci_width = base_width * abs(lr - 1.0) if lr != 1.0 else base_width
    
    lower_bound = max(0.1, lr - ci_width)
    upper_bound = lr + ci_width
    
    return (lower_bound, upper_bound)

def _apply_uncertainty_shrinkage(lr: float, ci_lower: float, ci_upper: float, shrinkage_factor: float = 0.3) -> float:
    """
    Apply shrinkage toward 1.0 (neutral evidence) when confidence interval is wide.
    Wider CI = more shrinkage toward neutral.
    """
    ci_width = ci_upper - ci_lower
    
    # Normalize CI width to shrinkage weight (0=no shrinkage, 1=full shrinkage to 1.0)
    # Wide CI (>2.0) gets significant shrinkage, narrow CI (<0.5) gets minimal
    if ci_width > 2.0:
        shrinkage_weight = min(0.8, shrinkage_factor * (ci_width / 2.0))
    elif ci_width < 0.5:
        shrinkage_weight = 0.1 * shrinkage_factor
    else:
        shrinkage_weight = shrinkage_factor * (ci_width - 0.5) / 1.5
    
    # Apply shrinkage: move LR toward 1.0 proportional to uncertainty
    shrunk_lr = lr + shrinkage_weight * (1.0 - lr)
    
    return max(0.1, shrunk_lr)  # Prevent extreme values

def _apply_group_caps(nutrient: str, feature_to_lr: Dict[str, float]) -> List[float]:
    """Return list of LRs after correlated-group caps."""
    lrs_out: List[float] = []
    used: Set[str] = set()
    groups = CORRELATED_GROUPS.get(nutrient.lower(), {})
    for g in groups.values():
        feats = g["features"]
        cap = float(g["max_log_lr"])
        logs: List[float] = []
        for f in feats:
            if f in feature_to_lr and f not in used:
                v = max(feature_to_lr[f], 1e-6)
                logs.append(math.log(v))
                used.add(f)
        if logs:
            capped = max(-cap, min(cap, sum(logs)))
            lrs_out.append(math.exp(capped))
    # pass-through
    for f, lr in feature_to_lr.items():
        if f not in used:
            lrs_out.append(max(lr, 1e-6))
    return lrs_out



try:
    # use the same normalizer everywhere
    from app.utils.vectorize import norm_token
except Exception:
    def norm_token(s):  # ultra-safe fallback
        import re
        if s is None: return ""
        s = str(s).strip().lower()
        s = s.replace("–","-").replace("—","-")
        s = re.sub(r"\s+","_",s)
        s = s.replace("/", "_").replace("-", "_")
        s = re.sub(r"[()'']", "", s)
        s = re.sub(r"[^a-z0-9_|]", "_", s)
        s = re.sub(r"_+", "_", s).strip("_")
        return s

# --- common alias bridge for Iron/Zinc survey ↔ LR map ---
ALIASES: Dict[str, str] = {
    # diet patterns
    "vegetarian": "diet_type_vegetarian_diet",
    "vegan": "diet_type_vegan_diet",
    # meat
    "red_meat_never": "red_meat_frequency_never",
    "red_meat_rarely": "red_meat_frequency_rarely",
    # absorption inhibitors / enhancers
    "tea_with_meals_daily": "tea_with_meals_daily",
    # GI/conditions
    "celiac_ibd_yes": "celiac_or_ibd_yes",
    "ibd_or_celiac_yes": "celiac_or_ibd_yes",
    "diarrhea_chronic_yes": "chronic_diarrhea_yes",
    # zinc-specific
    "oyster_intake_never": "oyster_consumption_never",
    "oyster_use_never": "oyster_consumption_never",
    # alcohol
    "alcohol_heavy": "alcohol_use_heavy",
    # pregnancy / lactation
    "pregnant_current": "pregnancy_status_current",
    "pregnancy_current": "pregnancy_status_current",
    "lactating_current": "lactation_current",
    # ppi
    "ppi_yes": "ppi_use_yes",
}

def _normalize_lr_map(lr_map: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
    """
    Normalize LR map keys and unify values to dicts with lr_pos/lr_neg (if present).
    Accepts values as float or {"lr_pos":..,"lr_neg":..}.
    """
    out: Dict[str, Dict[str, float]] = {}
    for k, v in (lr_map or {}).items():
        nk = norm_token(k)
        if isinstance(v, dict):
            lp = float(v.get("lr_pos", v.get("lr", 1.0)))
            ln = float(v.get("lr_neg", 1.0))
        else:
            lp = float(v)
            ln = 1.0
        out[nk] = {"lr_pos": max(lp, 1e-6), "lr_neg": max(ln, 1e-6)}
    return out

def _expand_user_tokens(user_tokens: Iterable[str]) -> Set[str]:
    """
    Normalize user tokens and add alias-mapped equivalents. Also keep base prefixes,
    e.g., 'red_meat_frequency_never' will imply base 'red_meat_frequency'.
    """
    normed: Set[str] = set()
    for t in (user_tokens or []):
        nt = norm_token(t)
        if not nt: 
            continue
        normed.add(nt)
        # base prefix (up to last '_') to enable prefix matches
        if "_" in nt:
            base = nt.rsplit("_", 1)[0]
            normed.add(base)
        # alias reverse mapping support (if user has target, also add alias key)
        for src, dst in ALIASES.items():
            if nt == dst:
                normed.add(src)
    # also add forward alias mapping
    for src, dst in ALIASES.items():
        if dst in normed:
            normed.add(src)
        if src in normed:
            normed.add(dst)
    return normed

def _match_key_to_token(lr_key: str, tokens: Set[str]) -> str | None:
    """
    Try to match a normalized LR key to one of the user's tokens.
    Supports:
      - exact match
      - A|B alternatives
      - '*' wildcard suffix (prefix match)
      - base-prefix match (if lr_key is a category like 'red_meat_frequency')
    Returns the matched user token (string) or None.
    """
    # alternatives: a|b|c
    if "|" in lr_key:
        for part in lr_key.split("|"):
            m = _match_key_to_token(part.strip(), tokens)
            if m: return m
        return None

    key = lr_key.strip()
    # wildcard "prefix_*"
    if key.endswith("*"):
        pref = key[:-1]
        for t in tokens:
            if t.startswith(pref):
                return t
        return None

    # exact
    if key in tokens:
        return key

    # base-prefix match: if key is a base like "red_meat_frequency"
    # match any token that starts with "red_meat_frequency_"
    pref = key + "_"
    for t in tokens:
        if t.startswith(pref):
            return t

    return None

def apply_likelihoods(user_tokens: Iterable[str], lr_map: Dict[str, Any], nutrient: str = "") -> Dict[str, Any]:
    """
    Apply LR+ (presence) given survey-only tokens with group-based de-duplication.
    Returns a dict with:
      - active_count
      - log_lr_sum
      - matches: [{"token": <user_token>, "lr": <float>, "key": <lr_key>}...]
    """
    # normalize sides
    user_tok = _expand_user_tokens(user_tokens)
    lr_norm = _normalize_lr_map(lr_map)

    # Build feature-to-LR mapping for group capping
    feature_to_lr: Dict[str, float] = {}
    matches: List[Dict[str, Any]] = []

    for raw_key, lrpair in lr_norm.items():
        # allow aliasing on the LR key too
        key = norm_token(raw_key)
        if key in ALIASES:
            key = norm_token(ALIASES[key])

        found = _match_key_to_token(key, user_tok)
        if not found:
            continue

        lr = float(lrpair.get("lr_pos", 1.0))
        lr = max(lr, 1e-6)
        
        # Extract metadata for uncertainty analysis
        sensitivity = lrpair.get("sensitivity")
        specificity = lrpair.get("specificity")
        
        # Estimate confidence interval and apply uncertainty shrinkage
        ci_lower, ci_upper = _estimate_lr_confidence_interval(lr, sensitivity, specificity)
        shrunk_lr = _apply_uncertainty_shrinkage(lr, ci_lower, ci_upper)
        
        # Store shrunk LR for group capping
        feature_to_lr[key] = shrunk_lr
        matches.append({
            "token": found, 
            "lr": lr,  # Original LR
            "shrunk_lr": shrunk_lr,  # Uncertainty-adjusted LR
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "key": raw_key, 
            "normalized_key": key
        })

    # Apply group-based de-duplication if nutrient is specified
    features_grouped = False
    if nutrient and feature_to_lr:
        # Use group caps to prevent correlated feature stacking
        capped_lrs = _apply_group_caps(nutrient, feature_to_lr)
        log_lr_sum = sum(math.log(max(lr, 1e-6)) for lr in capped_lrs)
        features_grouped = len(feature_to_lr) != len(capped_lrs)
        
        # Update matches with capping information
        for match in matches:
            match["group_capped"] = True
    else:
        # Fall back to simple summation
        log_lr_sum = sum(math.log(max(lr, 1e-6)) for lr in feature_to_lr.values())
        for match in matches:
            match["group_capped"] = False

    return {
        "active_count": len(matches),
        "log_lr_sum": log_lr_sum,
        "matches": matches,
        "features_grouped": features_grouped,
    }