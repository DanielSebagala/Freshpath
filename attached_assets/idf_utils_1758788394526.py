from __future__ import annotations
import math
from collections import Counter

from typing import Dict, List

def compute_idf_map(defs: List[dict], *, smoothing: float = 1.0, min_idf: float = 0.8, max_idf: float = 3.0) -> Dict[str, float]:
    """
    IDF over backend 'documents' (each deficiency entry is a doc of condition-tokens).
    Smooth + clip to keep weights stable across nutrients.
    """
    import math
    from app.utils.vectorize import norm_token

    N = max(1, len(defs))
    df: Dict[str, int] = {}

    for d in defs:
        conds = d.get("Weighted Conditions") or {}
        seen = set()
        for k in conds.keys():
            t = norm_token(k)
            if t not in seen:
                df[t] = df.get(t, 0) + 1
                seen.add(t)

    idf: Dict[str, float] = {}
    for t, c in df.items():
        # classic +1 smoothing, shifted by +1 so tokens present in all docs get ~1.0
        val = 1.0 + math.log((N + smoothing) / (c + smoothing))
        idf[t] = float(max(min(val, max_idf), min_idf))
    return idf
