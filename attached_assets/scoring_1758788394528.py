# app/utils/scoring.py
from __future__ import annotations

import math
from typing import List, Dict, Any, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

# Uses your shim: answers -> Series aligned to features
try:
    from app.utils.vectorize import vectorize, norm_token, answers_to_tokens
except Exception:
    from utils.vectorize import vectorize, norm_token, answers_to_tokens

# If you still import elsewhere:
try:
    from scipy.spatial.distance import cosine  # noqa: F401  (kept for backward compat)
except Exception:
    pass


# =========================
# LR handling utilities
# =========================

def _expand_lr_map_with_complements(lr_map: Dict[str, Dict[str, float]] | Dict[str, float]) -> Tuple[Dict[str, float], List[str]]:
    """
    Normalize LR values to {token: lr_pos_float}.
    Add complements ONLY for a conservative allow-list of features where the protective counterpart is clinically sensible.
    """
    # 1) normalize
    base: Dict[str, float] = {}
    for k, v in (lr_map or {}).items():
        if isinstance(v, dict):
            try:
                base[norm_token(k)] = float(v.get("lr_pos", 1.0))
            except Exception:
                base[norm_token(k)] = 1.0
        else:
            try:
                base[norm_token(k)] = float(v)
            except Exception:
                base[norm_token(k)] = 1.0

    expanded = dict(base)
    complemented: set[str] = set()

    # 2) allow-list for generic *_yes → *_no complements
    YESNO_ALLOWLIST = {
        "blood_donation_12mo",
        "gi_bleed_history",
        "postpartum_12mo",
        "celiac_or_ibd",           # OK for risk logic; careful in zinc/iron
        # deliberately NOT including ppi_use to avoid ppi_use_no false protection
    }

    for k, v in list(base.items()):
        if k.endswith("_yes"):
            stem = k[:-4]
            if stem in YESNO_ALLOWLIST:
                no_key = stem + "_no"
                if no_key not in expanded:
                    lr = max(1e-6, v)
                    comp = max(0.88, min(0.97, 1.0 / (lr ** 0.5)))  # slightly weaker inverse than before
                    expanded[no_key] = comp
                    complemented.add(no_key)

    # 3) domain complements (unchanged list; safe conservatism)
    pairs = [
        ("menses_flow_heavy",          "menses_flow_light",           0.72),
        ("menses_duration_days_7plus", "menses_duration_days_lt5",    0.82),
        ("red_meat_frequency_never",   "red_meat_frequency_weekly",   0.88),
        ("red_meat_frequency_rarely",  "red_meat_frequency_weekly",   0.92),
        ("tea_with_meals_daily",       "tea_with_meals_never",        0.94),
        ("tea_with_meals_weekly",      "tea_with_meals_never",        0.97),
        ("blood_donation_12mo_yes",    "blood_donation_12mo_no",      0.95),
        ("gi_bleed_history_yes",       "gi_bleed_history_no",         0.95),
        ("postpartum_12mo_yes",        "postpartum_12mo_no",          0.98),
    ]
    for pos_key, neg_key, neg_lr in pairs:
        if pos_key in base and neg_key not in expanded:
            expanded[neg_key] = float(neg_lr)
            complemented.add(neg_key)

    return expanded, sorted(complemented)


def apply_group_caps(nutrient: str, feature_to_lr: Dict[str, float]) -> List[float]:
    """
    Takes raw per-feature LRs, returns a list of LRs after per-group log-caps.
    Features not in any group pass through unchanged.
    """
    CORRELATED_GROUPS = {
        "iron": {
            "menses_group": {
                "features": [
                    "biological_sex_female",
                    "menses_flow_heavy",
                    "menses_duration_days_7plus",
                    "postpartum_12mo_yes",
                    "pregnancy_status_current",
                ],
                "max_log_lr": 1.0,   # cap ≈ e^1.0 ≈ 2.72
            },
            "diet_absorption_group": {
                "features": [
                    "diet_type_vegetarian_diet",
                    "red_meat_frequency_never",
                    "tea_with_meals_daily",
                    "celiac_or_ibd_yes",
                ],
                "max_log_lr": 0.9,   # ≈ e^0.9 ≈ 2.46
            },
        },
        "zinc": {
            "diet_absorption_group": {
                "features": [
                    "diet_type_vegetarian_diet",
                    "phytate_rich_diet_daily",
                    "red_meat_frequency_never",
                ],
                "max_log_lr": 0.9,   # ≈ 2.46
            },
            "gi_malabsorption_group": {
                "features": [
                    "celiac_or_ibd_yes",
                    "chronic_diarrhea_yes",
                    "bariatric_surgery_yes",
                ],
                "max_log_lr": 1.0,   # ≈ 2.72
            },
            "physiologic_demand_group": {
                "features": [
                    "pregnancy_status_current",
                    "lactation_current",
                ],
                "max_log_lr": 0.7,   # ≈ 2.01
            },
            "behavior_group": {
                "features": [
                    "alcohol_use_heavy",
                ],
                "max_log_lr": 0.4,   # ≈ 1.49
            },
        },
    }


    groups = CORRELATED_GROUPS.get((nutrient or "").lower(), {})
    used = set()
    out_lrs: List[float] = []

    for g in groups.values():
        feats = g.get("features", [])
        cap = float(g.get("max_log_lr", 1.0))
        logs = []
        for f in feats:
            if f in feature_to_lr and f not in used:
                val = max(feature_to_lr[f], 1e-9)
                logs.append(math.log(val))
                used.add(f)
        if logs:
            capped = max(-cap, min(cap, sum(logs)))
            out_lrs.append(math.exp(capped))

    # pass-through non-grouped
    for f, v in feature_to_lr.items():
        if f not in used:
            out_lrs.append(max(v, 1e-9))

    return out_lrs


def bayes_update_log_odds(prior_p: float, lrs: List[float], max_abs_log_odds: float = 3.0) -> float:
    """
    prior_p: prior probability in (0,1)
    lrs: list of likelihood ratios to apply (LR+ if feature present, LR- if explicitly absent)
    max_abs_log_odds: cap on |log-odds| to avoid runaway confidence (~90-95% cap)
    """
    prior_p = min(max(prior_p, 1e-6), 1 - 1e-6)
    log_odds = math.log(prior_p / (1 - prior_p))
    for lr in lrs:
        if lr is None:
            continue
        lr = max(lr, 1e-9)
        log_odds += math.log(lr)
    # soft cap
    log_odds = max(-max_abs_log_odds, min(max_abs_log_odds, log_odds))
    posterior_p = 1.0 / (1.0 + math.exp(-log_odds))
    return posterior_p


# --- Risk buckets and summarizer ---
RISK_BUCKETS = [
    (0.10, "Very Low"),    # <10%
    (0.25, "Low"),         # 10–25%
    (0.50, "Moderate"),    # 25–50%
    (0.75, "High"),        # 50–75%
    (1.01, "Very High"),   # ≥75%
]


def summarize_posterior(nutrient: str, posterior: float, active_lr_count: int) -> dict[str, str | float]:
    p = max(0.0, min(1.0, float(posterior)))
    # Wider band when few signals; narrows as active_lr_count grows
    width = 0.20 / (1 + 0.5 * max(0, int(active_lr_count)))  # starts at ±20pp
    lo, hi = max(0.0, p - width), min(1.0, p + width)
    # bucket
    level = "Very High"
    for cut, label in RISK_BUCKETS:
        if p < cut:
            level = label
            break
    return {
        "likelihood": round(p * 100, 1),
        "risk_level": level,
        "confidence_interval": f"{round(lo * 100, 1)}–{round(hi * 100, 1)}%",
        "risk_summary": f"{level} risk for {nutrient} deficiency – posterior {round(p * 100, 1)}%",
    }


# =========================
# Similarity helper
# =========================
def _mean_sim_if_overlap(user_vec, case_df, min_shared: int = 2) -> float | None:
    """
    Return mean cosine similarity between the user vector and all case vectors
    ONLY if the user has at least `min_shared` non-zero features.
    Handles alignment to case_df columns when user_vec is a pandas Series.
    Returns None if not computable.
    """
    try:
        if case_df is None or getattr(case_df, "empty", False):
            return None

        # Align user vector to case matrix columns if possible
        if hasattr(user_vec, "reindex"):
            uv = user_vec.reindex(case_df.columns).fillna(0.0)
            u = uv.to_numpy(dtype=float).reshape(1, -1)
        else:
            u = np.asarray(user_vec, dtype=float).reshape(1, -1)
            if u.shape[1] != case_df.shape[1]:
                return None

        # Require some overlap of active features to avoid spurious sims
        if (u > 0).sum() < min_shared:
            return None

        sims = cosine_similarity(u, case_df.values.astype(float))
        return float(sims.mean())
    except Exception:
        return None


# =========================
# Evaluation helpers
# =========================
def _safe_lr_pos(v) -> float:
    if isinstance(v, dict):
        return float(v.get("lr_pos", 1.0))
    return float(v)


def evaluate_cases(nutrient: str):
    """
    General evaluator for "Iron" or "Zinc".
    Uses prevalence prior, LR+, and reports default + best-threshold metrics.
    SAFE to DataFrames (no boolean 'or' on DF).
    """
    import os
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

    nutrient = (nutrient or "").capitalize()
    try:
        from app.utils.context import ensure_context
    except Exception:
        from utils.context import ensure_context

    APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ctx = ensure_context(app_root=APP_ROOT, nutrients=["Iron", "Zinc"])

    # ---- fetch vectors WITHOUT boolean 'or' on DataFrames ----
    mat_key    = f"{nutrient.lower()}_case_vectors"
    labels_key = f"{nutrient.lower()}_case_labels"
    lr_key     = f"{nutrient.lower()}_lr_map"

    vectors = ctx.get(mat_key)
    if vectors is None:
        case_mats = ctx.get("case_mats")
        if case_mats is not None:
            vectors = case_mats.get(nutrient)

    if vectors is None:
        return {"nutrient": nutrient, "samples": 0, "metrics": None, "note": f"No {nutrient} case matrix found."}

    # to numpy + feature names
    if hasattr(vectors, "values"):  # pandas DataFrame
        X = vectors.values.astype(float)
        feature_names = list(vectors.columns)
    else:
        X = np.asarray(vectors, dtype=float)
        feature_names = ctx.get(f"{nutrient.lower()}_features") or sorted((ctx.get("vocab") or {}).keys())

    if X.size == 0 or X.shape[0] == 0:
        return {"nutrient": nutrient, "samples": 0, "metrics": None, "note": f"No {nutrient} cases available."}

    # labels and LR map
    labels = ctx.get(labels_key)
    if labels is None:
        case_labels = ctx.get("case_labels")
        if case_labels is not None:
            labels = case_labels.get(nutrient)
    if labels is None:
        labels = [0] * X.shape[0]
    labels = np.asarray(labels, dtype=int)

    lr_map_raw = ctx.get(lr_key, {}) or {}

    def lr_pos_for(key: str) -> float:
        v = lr_map_raw.get(key, 1.0)
        return _safe_lr_pos(v)

    # diagnostics
    active = int((X > 0).sum())
    covered = 0
    for i in range(X.shape[0]):
        nz = np.where(X[i] > 0)[0]
        for j in nz:
            if feature_names[j] in lr_map_raw:
                covered += 1

    pos_rate = float(labels.mean()) if labels.size else 0.0
    prior = min(max(pos_rate if pos_rate > 0 else 0.1, 1e-6), 1 - 1e-6)

    # posteriors
    post = np.zeros(X.shape[0], dtype=float)
    for i in range(X.shape[0]):
        odds = prior / (1.0 - prior)
        nz = np.where(X[i] > 0)[0]
        for j in nz:
            odds *= lr_pos_for(feature_names[j])
        post[i] = odds / (1.0 + odds)

    def score_at(t: float):
        p = (post >= t).astype(int)
        return {
            "threshold": round(t, 3),
            "accuracy":  accuracy_score(labels, p),
            "precision": precision_score(labels, p, zero_division=0),
            "recall":    recall_score(labels, p, zero_division=0),
            "f1":        f1_score(labels, p, zero_division=0),
            "pred_pos_rate": float(p.mean()),
        }

    metrics_default = score_at(0.5)
    cand = np.unique(post)
    best = metrics_default
    for t in cand:
        m = score_at(float(t))
        if (m["f1"], m["recall"], m["precision"]) > (best["f1"], best["recall"], best["precision"]):
            best = m

    return {
        "nutrient": nutrient,
        "samples": int(X.shape[0]),
        "metrics": metrics_default,
        "best_threshold": best,
        "diagnostics": {
            "lr_map_size": len(lr_map_raw),
            "active_feature_count": active,
            "covered_active_features": covered,
            "prevalence_prior": prior,
        },
    }


def evaluate_iron_cases():
    return evaluate_cases("Iron")


def evaluate_zinc_cases():
    return evaluate_cases("Zinc")


# =========================
# Main scoring pipeline
# =========================

def compute_scores(
    user_answers: Dict[str, Any],
    deficiencies: List[Dict[str, Any]],
    *,
    idf_map: Dict[str, float],
    specificity_factors: Dict[str, float],
    suppression_index: Dict[str, List[Dict[str, Any]]],
    ctx: Dict[str, Any] | None = None,
) -> List[Dict[str, Any]]:
    """
    Scoring with normalized tokens, suppressions, cross-effects,
    LR + case-sim boost with calibrated Bayes.
    NOTE: we compute LR evidence directly here to guarantee active LR counts and
          to ensure the log-LR cap is actually applied in the posterior.
    """
    import os

    # Build/ensure runtime context
    if ctx is None:
        try:
            from app.utils.context import build_context
        except Exception:
            from utils.context import build_context  # flat layout fallback
        APP_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ctx = build_context(app_root=APP_ROOT, nutrients=["Iron", "Zinc"])

    # Optional prevalence-prior import
    _have_prev = False
    try:
        from app.utils.context import get_prevalence_prior
        _have_prev = True
    except Exception:
        try:
            from context import get_prevalence_prior
            _have_prev = True
        except Exception:
            _have_prev = False

    # Infer sex if user didn't directly answer (for prior only)
    def _infer_user_demo(ans: Dict[str, Any]) -> Dict[str, Any]:
        demo = {}
        sex = (ans.get("biological_sex") or ans.get("sex") or "").strip().lower()
        if sex in ("female", "male"):
            demo["sex"] = sex
        else:
            for k in ans.keys():
                kk = k.lower()
                if "menses" in kk or "pregnancy_status" in kk or "postpartum" in kk:
                    demo["sex"] = "female"
                    break
        # Opportunistically pass through a few fields used by priors
        if "diet_type" in ans:
            demo["diet_type"] = ans["diet_type"]
        if "pregnancy_status" in ans:
            v = ans["pregnancy_status"]
            demo["pregnancy_status"] = v[0] if isinstance(v, list) and v else v
        if "celiac_or_ibd" in ans:
            demo["celiac_or_ibd"] = ans["celiac_or_ibd"]
        if "chronic_diarrhea" in ans:
            demo["chronic_diarrhea"] = ans["chronic_diarrhea"]
        if "alcohol_use" in ans:
            demo["alcohol_use"] = ans["alcohol_use"]
        return demo

    user_demo = _infer_user_demo(user_answers)

    # Canonical tokens from answers
    user_tokens_list = answers_to_tokens(user_answers)  # relies on your updated vectorize
    user_tokens = set(norm_token(t) for t in user_tokens_list)

    results: List[Dict[str, Any]] = []
    print("🧬 User answers:", user_answers)
    print(f"🧩 Canonical tokens ({len(user_tokens)}):", sorted(user_tokens))

    # Nutrient-specific max total log-LR cap (survey-only beta)
    MAX_LOG_LR_SUM = {
        "iron": 1.40,   # ≈ e^1.40 ≈ 4.05 max multiplicative lift from survey LRs
        "zinc": 1.50,   # ≈ e^1.50 ≈ 4.48
    }

    # Survey-only posterior hard caps (no labs in beta)
    POSTERIOR_CAP = {
        "iron": 0.82,
        "zinc": 0.88,
    }

    for entry in deficiencies:
        display_name = (entry.get("Deficiency") or entry.get("name") or "").strip()
        logic_name   = display_name.lower()

        weighted         = entry.get("Weighted Conditions", {}) or {}
        suppressive_defs = entry.get("Suppression Conditions", {}) or entry.get("Suppressive Conditions", {}) or {}
        cross_weights    = entry.get("Cross Weights", {}) or {}
        cross_amplifiers = entry.get("Cross Amplifiers", {}) or {}

        # Normalize backend maps defensively (build_context should already do this)
        weighted = {norm_token(k): float(v) for k, v in weighted.items()}
        suppressive_defs = {norm_token(k): float(v) for k, v in suppressive_defs.items()}
        if cross_weights:
            cw = {}
            for k, v in cross_weights.items():
                if "|" in k:
                    a, b = k.split("|", 1)
                    cw[f"{norm_token(a)}|{norm_token(b)}"] = float(v)
                else:
                    cw[norm_token(k)] = float(v)
            cross_weights = cw
        if cross_amplifiers:
            ca = {}
            for k, v in cross_amplifiers.items():
                if "|" in k:
                    a, b = k.split("|", 1)
                    ca[f"{norm_token(a)}|{norm_token(b)}"] = float(v)
                else:
                    ca[norm_token(k)] = float(v)
            cross_amplifiers = ca

        # ----------------------
        # Heuristic survey score
        # ----------------------
        score = 0.0
        matched_tokens: List[str] = []
        for tok, w in weighted.items():
            if tok in user_tokens:
                idf  = float(idf_map.get(tok, 1.0))
                spec = float(specificity_factors.get(tok, 1.0))
                contrib = float(w) * idf * spec
                if contrib > 0:
                    score += contrib
                    matched_tokens.append(tok)

        # Backend suppressions (subtract if the exact suppressive token is present)
        for cond_key, neg_w in (suppressive_defs or {}).items():
            if cond_key in user_tokens:
                score = max(0.0, score - float(neg_w))

        # Supplement-based suppressions (support two schema styles)
        supp_list = user_answers.get("supplement_use", [])
        supp_list = supp_list if isinstance(supp_list, list) else [supp_list]
        if suppression_index:
            # Style A: {"iron": {"multivitamin": -0.8, ...}}
            supA = suppression_index.get(logic_name, {})
            if isinstance(supA, dict) and supA:
                weight = 0.0
                for s in supp_list:
                    weight = min(weight, float(supA.get(norm_token(s), 0.0)))
                # Small damping if taking relevant supplements
                score *= (1.0 + 0.2 * weight)
            else:
                # Style B: {"multivitamin": [{"nutrient":"iron","weight":-0.8}, ...]}
                for s in supp_list:
                    arr = suppression_index.get(s, [])
                    for m in arr or []:
                        if norm_token(m.get("nutrient", "")) == logic_name:
                            score = max(0.0, score - float(m.get("weight", 0.0)))

        # Cross-weights / amplifiers on matched survey tokens
        for i in range(len(matched_tokens)):
            for j in range(i + 1, len(matched_tokens)):
                a, b = matched_tokens[i], matched_tokens[j]
                pair1, pair2 = f"{a}|{b}", f"{b}|{a}"
                if pair1 in cross_weights:
                    score *= float(cross_weights[pair1])
                elif pair2 in cross_weights:
                    score *= float(cross_weights[pair2])
                if pair1 in cross_amplifiers:
                    score *= float(cross_amplifiers[pair1])
                elif pair2 in cross_amplifiers:
                    score *= float(cross_amplifiers[pair2])

        # Cap synergy before Bayesian
        max_possible = sum(float(v) for v in weighted.values()) or 1.0
        synergy_cap = 1.5
        score = min(score, max_possible * synergy_cap)

        # ----------------------
        # Bayesian update (LRs)
        # ----------------------
        # Prefer ctx["lr_maps"][display_name], fallback to legacy key
        lr_map_raw = (ctx.get("lr_maps", {}) or {}).get(display_name, {})
        if not lr_map_raw:
            lr_map_raw = ctx.get(f"{logic_name}_lr_map", {}) or {}

        # Normalize LR map -> {token: lr_pos_float} and add safe complements
        lr_simple, _complemented = _expand_lr_map_with_complements(lr_map_raw)

        # Match user tokens to LR keys (exact, normalized)
        user_lr_tokens = [t for t in user_tokens if t in lr_simple]
        feature_to_lr = {t: float(lr_simple[t]) for t in user_lr_tokens}

        # Light correlated group caps (avoid double counting correlated evidence)
        lrs_for_bayes = apply_group_caps(display_name, feature_to_lr)

        # ---- NEW: compute and CLAMP total log-LR, and USE it downstream ----
        total_log = 0.0
        for lr in lrs_for_bayes:
            lr = max(1e-9, float(lr))
            total_log += math.log(lr)
        cap = MAX_LOG_LR_SUM.get(logic_name, 1.20)
        total_log = max(-cap, min(cap, total_log))
        log_lr_sum = total_log  # <-- use the clamped value

        active_lr_count = len(user_lr_tokens)

        # Heuristic baseline blended with prior when available
        base_heur = max(0.05, min(0.85, (score / (max_possible * 1.25)) if max_possible else 0.05))

        use_prev = _have_prev and logic_name in ("iron", "zinc")
        if use_prev:
            prev = max(0.01, min(0.85, float(get_prevalence_prior(logic_name, user_demo))))
            prior = 0.75 * prev + 0.25 * base_heur
        else:
            prior = base_heur

        # Log-odds update with CLAMPED log-LR sum
        prior = max(1e-6, min(1.0 - 1e-6, prior))
        logit = math.log(prior / (1.0 - prior)) + log_lr_sum
        posterior = 1.0 / (1.0 + math.exp(-logit))

        # Case-similarity lift (light nudge)
        feats    = ctx.get(f"{logic_name}_features", [])
        user_vec = vectorize(user_answers, feats)
        case_df  = ctx.get(f"{logic_name}_case_vectors")
        sim = _mean_sim_if_overlap(user_vec, case_df, min_shared=2)
        if sim is not None:
            lift = 0.30 if logic_name == "iron" else 0.20
            posterior *= (1.0 + lift * sim)

        # ---- Survey-only beta posterior caps (apply AFTER lift) ----
        if logic_name in POSTERIOR_CAP:
            posterior = min(posterior, POSTERIOR_CAP[logic_name])

        posterior = min(posterior, 0.99)  # safety ceiling

        # ----------------------
        # Assemble output row
        # ----------------------
        pos_evidence = [t for t in user_lr_tokens if lr_simple.get(t, 1.0) > 1.0]
        neg_evidence = [t for t in user_lr_tokens if lr_simple.get(t, 1.0) < 1.0]

        out = {
            "name": display_name,
            "score": round(score, 3),
            "matched_risks": sorted(set(matched_tokens)),
            "suggested_foods": entry.get("Suggested Foods", []),
            "Weighted Conditions": weighted,
            "active_lr_count": int(active_lr_count),
            "lr_answer_coverage": round((len(user_lr_tokens) / max(1, len(user_tokens))), 3),
            "lr_map_coverage": round((len(user_lr_tokens) / max(1, len(lr_simple))), 3),
            "evidence": {
                "risk_tokens": sorted(set(pos_evidence)),
                "protective_tokens": sorted(set(neg_evidence)),
            },
        }

        # Posterior summary block
        out.update(summarize_posterior(display_name, posterior, active_lr_count=active_lr_count))
        out["bayesian_posterior_pct"] = out["likelihood"]  # keep parallel field for downstream

        # Explanation
        if not matched_tokens and active_lr_count == 0:
            sex_txt = f" (sex inferred: {user_demo.get('sex')})" if (user_demo.get("sex") and logic_name == "iron") else ""
            if _have_prev:
                out["explanation"] = f"No survey or LR signals matched; used prevalence prior{sex_txt}."
            else:
                out["explanation"] = "No survey or LR signals matched; baseline prior applied."
        else:
            pieces = []
            if pos_evidence:
                pieces.append(f"risk signals: {', '.join(sorted(pos_evidence)[:6])}{'…' if len(pos_evidence) > 6 else ''}")
            if neg_evidence:
                pieces.append(f"protective signals: {', '.join(sorted(neg_evidence)[:6])}{'…' if len(neg_evidence) > 6 else ''}")
            out["explanation"] = "Bayesian update applied" + (f" ({'; '.join(pieces)})." if pieces else ".")

        # Debug for this nutrient
        print(f"[scoring:{display_name}] matched_survey={len(matched_tokens)} "
              f"active_lr={active_lr_count} posterior={out['likelihood']}% "
              f"user_lr_tokens={user_lr_tokens[:10]}{'…' if len(user_lr_tokens) > 10 else ''}")

        results.append(out)

    return results



# =========================
# Normalization / Presentation
# =========================

def normalize_scores(
    deficiency_scores: List[Dict[str, Any]],
    thresholds: Dict[str, float] | None = None,
) -> List[Dict[str, Any]]:
    """
    Normalize raw scores into likelihood percentages and risk levels.
    If a Bayesian posterior is provided, format *without* overwriting
    fields already set by the scoring step. Adds a 'Very Low' band for <10%.
    """
    if thresholds is None:
        thresholds = {
            "very_low": 10.0,  # <10%
            "low": 25.0,       # 10–25%
            "moderate": 65.0,  # 25–65%
            "high": 85.0,      # 65–85% (Very High is >=85% implicitly)
        }

    def _band_for(pct: float) -> str:
        if pct >= thresholds["high"]:
            return "High"
        elif pct >= thresholds["moderate"]:
            return "Moderate"
        elif pct >= thresholds["very_low"]:
            return "Low"
        else:
            return "Very Low"

    out: List[Dict[str, Any]] = []
    for entry in deficiency_scores:
        # If the entry already has a properly formatted summary (e.g., from compute_scores),
        # DO NOT overwrite it.
        ci = entry.get("confidence_interval")
        already_formatted = (
            entry.get("likelihood") is not None
            and isinstance(ci, str)
            and ("–" in ci or "-" in ci)  # range-like
            and "risk_summary" in entry
        )
        if already_formatted:
            if "explanation" not in entry and not entry.get("matched_risks"):
                entry["explanation"] = "No survey risk factors matched; baseline prior applied."
            out.append(entry)
            continue

        # No Bayesian posterior -> fall back to heuristic scaling of the raw score
        wmap = entry.get("Weighted Conditions", {}) or {}
        max_possible = sum(wmap.values()) or 1.0
        score = float(entry.get("score", 0.0) or 0.0)

        base_pct = min((score / max_possible) * 100.0, 100.0)
        matched = len(entry.get("matched_risks", []))
        total_keys = len(wmap)
        completeness = (matched / total_keys) if total_keys else 0.0
        likelihood = base_pct * (1.0 + 0.15 * completeness)
        likelihood = round(max(0.1, min(likelihood, 99.9)), 1)
        level = _band_for(likelihood)

        entry["likelihood"] = likelihood
        entry["risk_level"] = level
        # Heuristic mode: give a wider CI, since this is not Bayes-calibrated
        width = 25.0 / (1 + 0.5 * max(1, matched))
        lo = max(0.0, likelihood - width)
        hi = min(100.0, likelihood + width)
        entry["confidence_interval"] = f"{round(lo,1)}–{round(hi,1)}%"
        entry["risk_summary"] = f"{level} risk for {entry.get('name','?')} deficiency – estimated {likelihood}%"

        if "explanation" not in entry and not entry.get("matched_risks"):
            entry["explanation"] = "No survey risk factors matched; baseline prior applied."

        out.append(entry)

    out.sort(key=lambda e: e.get("likelihood", 0.0), reverse=True)
    return out
