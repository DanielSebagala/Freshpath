# app/utils/case_boosting.py
from __future__ import annotations
from typing import List, Dict, Any, Iterable, Sequence
import os, json
import numpy as np

from app.utils.vectorize import norm_token


# -----------------------------
# Case loading & matrix builder
# -----------------------------
def load_cases_from_db(path: str, nutrient: str) -> List[Dict[str, Any]]:
    """
    Load list[{"tokens": [...], "label": 0/1}] from a JSON file.
    Accepts variants like {"features":[...]} or {"case_tokens":[...]}.
    Filters to this nutrient if the file stores a 'nutrient' field per case.
    """
    import json, os
    if not path or not os.path.isfile(path):
        return []
    try:
        raw = json.load(open(path, "r", encoding="utf-8"))
    except Exception:
        return []

    out: List[Dict[str, Any]] = []
    for c in raw if isinstance(raw, list) else (raw.get("cases") or []):
        toks = c.get("tokens") or c.get("features") or c.get("case_tokens") or []
        lbl  = int(c.get("label", c.get("y", 0)))
        nut  = (c.get("nutrient") or "").lower()
        if nut and nut != nutrient.lower():
            continue
        out.append({"tokens": toks, "label": lbl})
    return out



def build_case_matrix_from_cases(cases: List[Dict[str, Any]], vocab: Dict[str, int], idf: Dict[str, float]) -> "np.ndarray | None":
    """
    Build a TF-IDF-like presence matrix (rows=cases, cols=sorted vocab keys).
    Value = idf[token] if token present in case else 0.0
    """
    import numpy as np
    if not cases or not vocab:
        return None
    m = np.zeros((len(cases), len(vocab)), dtype=np.float32)
    for i, c in enumerate(cases):
        for t in c.get("tokens") or []:
            j = vocab.get(t)
            if j is not None:
                m[i, j] = float(idf.get(t, 1.0))
    return m

# -----------------------------
# Similarity utilities (NEW)
# -----------------------------
def _answers_to_tokens(answers: Dict[str, Any]) -> List[str]:
    """
    Convert a survey answers dict into token list ('key_value').
    """
    toks: List[str] = []
    for k, v in (answers or {}).items():
        if isinstance(v, list):
            for item in v:
                toks.append(norm_token(f"{k}_{item}"))
        else:
            toks.append(norm_token(f"{k}_{v}"))
    return [t for t in toks if t]


def _vector_from_tokens(tokens: Iterable[str],
                        feature_list: Sequence[str],
                        idf: Dict[str, float]) -> np.ndarray:
    """
    Build a 1 x D vector aligned to feature_list with idf weights.
    """
    vec = np.zeros((len(feature_list),), dtype=float)
    pos = {k: i for i, k in enumerate(feature_list)}
    for t in tokens:
        j = pos.get(t)
        if j is not None:
            vec[j] = float(idf.get(t, 1.0))
    return vec


def cosine_sim(vec: np.ndarray, mat: np.ndarray) -> float:
    """
    Compute mean cosine similarity between a single 1xD vector and rows in mat (N x D).
    Safe for empty/zero-norm inputs; returns 0.0 if not computable.
    """
    if vec is None or mat is None:
        return 0.0
    if vec.ndim == 1:
        v = vec
    else:
        v = vec.reshape(-1)
    if mat.size == 0 or v.size == 0:
        return 0.0

    # norms
    vnorm = np.linalg.norm(v)
    if vnorm == 0:
        return 0.0
    mnorms = np.linalg.norm(mat, axis=1)
    mask = mnorms > 0
    if not mask.any():
        return 0.0

    # dot products for non-zero rows
    dots = mat[mask] @ v
    sims = dots / (mnorms[mask] * vnorm)
    if sims.size == 0:
        return 0.0
    # clamp numerical noise
    sims = np.clip(sims, -1.0, 1.0)
    return float(sims.mean())


def boost_from_cases(
    user_input: Dict[str, Any] | List[str],
    case_matrix,                      # pandas.DataFrame OR np.ndarray
    vocab: Dict[str, float],
    idf: Dict[str, float],
    *,
    floor: float = 0.5,
    ceil: float = 1.0,
) -> float:
    """
    Compute a multiplicative boost factor based on case similarity.
    - user_input: answers dict OR pre-tokenized List[str]
    - case_matrix: DataFrame (values) or ndarray with columns sorted(vocab.keys())
    - floor..ceil: map similarity [0..1] -> boost in [floor..ceil]

    Returns a float in [floor, ceil].
    """
    # feature space
    feature_list = sorted(vocab.keys())

    # user tokens
    if isinstance(user_input, dict):
        tokens = _answers_to_tokens(user_input)
    else:
        tokens = [norm_token(t) for t in (user_input or [])]

    user_vec = _vector_from_tokens(tokens, feature_list, idf)

    # case mat -> ndarray
    if hasattr(case_matrix, "values"):
        M = np.asarray(case_matrix.values, dtype=float)
    else:
        M = np.asarray(case_matrix, dtype=float)

    sim = cosine_sim(user_vec, M)  # 0..1
    sim = max(0.0, min(1.0, sim))
    return float(floor + (ceil - floor) * sim)
