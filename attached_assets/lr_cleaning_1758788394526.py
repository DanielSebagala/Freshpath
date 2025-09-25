import json
import math
from typing import Dict, Any
import math

# === BEGIN: tolerant LR loader + key normalizer ===
import re
from typing import Any, Dict

_slug = re.compile(r"[^a-z0-9_|]+")

def _norm_token(s: str) -> str:
    if s is None: return ""
    s = str(s).strip().lower()
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", "_", s)
    s = s.replace("/", "_").replace("-", "_")
    s = re.sub(r"[()'’]", "", s)
    s = re.sub(r"[^a-z0-9_|]", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s

def _alias_key(k: str) -> str:
    # Map old/synonym prefixes to canonical ones
    if k.startswith("physical_discomforts_"):
        return "physical_or_emotional_discomforts_" + k[len("physical_discomforts_"):]
    return k

def coerce_lr_map(raw: Any) -> Dict[str, Dict[str, float]]:
    """
    Accepts:
      - {"token": 2.1, ...}  (float means lr_pos; lr_neg=1.0)
      - {"token": {"lr_pos":..., "lr_neg":...}, ...}
      - [{"feature":"token","lr_pos":...,"lr_neg":...}, ...]
    Returns: {normalized_token: {"lr_pos": float, "lr_neg": float}}
    """
    out: Dict[str, Dict[str, float]] = {}

    if isinstance(raw, list):
        temp = {}
        for r in raw:
            if isinstance(r, dict):
                key = r.get("feature") or r.get("token") or r.get("name") or r.get("key")
                if key: temp[str(key)] = r
        raw = temp

    if not isinstance(raw, dict):
        return out

    def _clamp(x: float, lo: float = 0.01, hi: float = 20.0) -> float:
        try:
            return max(lo, min(float(x), hi))
        except Exception:
            return 1.0

    for k, v in raw.items():
        key = _norm_token(_alias_key(k))
        if not key:
            continue
        if isinstance(v, dict):
            lp = v.get("lr_pos") or v.get("LR+") or v.get("lr") or v.get("pos")
            ln = v.get("lr_neg") or v.get("LR-") or v.get("neg") or 1.0
            try:
                out[key] = {"lr_pos": _clamp(lp), "lr_neg": _clamp(ln)}
            except Exception:
                pass
        else:
            # float-like → lr_pos with lr_neg=1.0
            try:
                out[key] = {"lr_pos": _clamp(v), "lr_neg": 1.0}
            except Exception:
                pass
    return out
# === END: tolerant LR loader + key normalizer ===



def clean_lr_map(lr_map, max_val=20.0, min_val=0.01):
    cleaned = {}
    for k, v in (lr_map or {}).items():
        if not isinstance(v, dict):
            continue
        lp = float(v.get("lr_pos", 1.0))
        ln = float(v.get("lr_neg", 1.0))
        if not math.isfinite(lp) or lp <= 0: lp = 1.0
        if not math.isfinite(ln) or ln <= 0: ln = 1.0
        cleaned[k] = {
            "sensitivity": float(v.get("sensitivity", 0.5)),
            "specificity": float(v.get("specificity", 0.5)),
            "lr_pos": min(max(lp, min_val), max_val),
            "lr_neg": min(max(ln, min_val), max_val),
        }
    return cleaned
