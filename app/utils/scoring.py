# app/utils/scoring.py

from __future__ import annotations
import os
import json
import math
from typing import Dict, Any, Tuple, List, Set, Optional
import numpy as np

# Import the normalization utilities we use everywhere
try:
    from app.utils.vectorize import norm_token, answers_to_tokens
    from app.utils.compute_lr import apply_likelihoods
    from app.utils.context import get_prevalence_prior
    from app.utils.case_boosting import boost_from_cases
except Exception:
    # fallback imports for flat structure
    from utils.vectorize import norm_token, answers_to_tokens
    from utils.compute_lr import apply_likelihoods
    from utils.context import get_prevalence_prior
    from utils.case_boosting import boost_from_cases

# ============= Main scoring pipeline ==============

def score_single_nutrient(
    nutrient: str,
    user_tokens: List[str],
    context: Dict[str, Any],
    user_demo: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Main single-nutrient scoring function.
    Returns: {"deficiency_probability": float, "details": {...}}
    """
    
    # Debug logging for Emma's case
    print(f"\n=== DEBUG SCORING {nutrient} ===")
    print(f"User tokens: {user_tokens}")
    print(f"User demo: {user_demo}")
    
    # Get basic prevalence prior
    prior = get_prevalence_prior(nutrient, user_demo)
    prior_odds = prior / (1.0 - prior)
    print(f"Prior: {prior}, Prior odds: {prior_odds}")
    
    # Get LR map for this nutrient
    lr_map = context.get("lr_maps", {}).get(nutrient, {})
    if not lr_map:
        return {
            "deficiency_probability": prior,
            "details": {
                "prior": prior,
                "no_lr_map": True,
                "final_probability": prior,
            }
        }
    
    # Apply basic likelihood computation with group-based de-duplication
    lr_result = apply_likelihoods(user_tokens, lr_map, nutrient)
    log_lr_sum = lr_result.get("log_lr_sum", 0.0)
    print(f"LR result: {lr_result}")
    print(f"Log LR sum: {log_lr_sum}")
    if lr_result.get("features_grouped", False):
        print(f"Correlated feature grouping applied to prevent stacking")
    
    # Out-of-Distribution (OOD) detection for low-evidence scenarios
    total_tokens = len(user_tokens)
    matched_tokens = lr_result.get("active_count", 0)
    token_coverage = matched_tokens / max(total_tokens, 1)
    
    # Define OOD thresholds
    MIN_COVERAGE_THRESHOLD = 0.3  # 30% of tokens should match LR map
    MIN_MATCHED_TOKENS = 3        # At least 3 strong evidence tokens
    
    is_ood = (
        token_coverage < MIN_COVERAGE_THRESHOLD or 
        matched_tokens < MIN_MATCHED_TOKENS or
        total_tokens < 5  # Very sparse input
    )
    
    ood_reason = None
    if is_ood:
        if token_coverage < MIN_COVERAGE_THRESHOLD:
            ood_reason = f"Low token coverage: {token_coverage:.1%} of input matched known evidence patterns"
        elif matched_tokens < MIN_MATCHED_TOKENS:
            ood_reason = f"Insufficient evidence: only {matched_tokens} strong indicators found"
        elif total_tokens < 5:
            ood_reason = f"Sparse input: only {total_tokens} features provided"
    
    print(f"OOD Detection - Coverage: {token_coverage:.1%}, Matched: {matched_tokens}/{total_tokens}, OOD: {is_ood}")
    if ood_reason:
        print(f"OOD Reason: {ood_reason}")
    
    # Initialize scores
    weight_score = 0.0
    supp_score = 0.0
    cross_score = 0.0
    amp_score = 0.0
    
    # Get nutrient-specific weights/suppressions from backend deficiency data
    nutrient_def = None
    for d in context.get("deficiencies", []):
        if d.get("Deficiency", "").lower() == nutrient.lower():
            nutrient_def = d
            break
    
    if nutrient_def:
        # Get tokens that already have LR entries to avoid double-counting (normalize for comparison)
        lr_tokens_raw = lr_result.get("matches", [])
        lr_tokens_norm = {norm_token(t) for t in lr_tokens_raw}
        
        # Apply weighted conditions (excluding tokens already in LR map)
        weight_score = _apply_weighted_conditions_filtered(user_tokens, nutrient_def.get("Weighted Conditions", {}), lr_tokens_norm)
        
        # Apply suppressions (excluding tokens already in LR map)
        supp_score = _apply_suppressions_filtered(user_tokens, nutrient_def.get("Suppression Conditions", {}), lr_tokens_norm)
        
        # Apply cross weights (interactions) - these are valid cross-interactions
        cross_score = _apply_cross_weights(user_tokens, nutrient_def.get("Cross Weights", {}))
        
        # Apply cross amplifiers
        amp_score = _apply_cross_amplifiers(user_tokens, nutrient_def.get("Cross Amplifiers", {}))
        
        # Combine scores with the LR result
        log_lr_sum += weight_score + cross_score + amp_score + supp_score
        print(f"Additional scores - Weight: {weight_score}, Cross: {cross_score}, Amp: {amp_score}, Supp: {supp_score}")
        print(f"Total log LR sum after all adjustments: {log_lr_sum}")
    
    # Apply case-based boosting if available
    case_matrix = context.get("case_mats", {}).get(nutrient)
    vocab = context.get("vocab", {})
    idf_map = context.get("idf_map", {})
    
    boost_factor = 1.0
    if case_matrix is not None and not case_matrix.empty and vocab and idf_map:
        try:
            boost_factor = boost_from_cases(
                user_tokens,
                case_matrix,
                vocab,
                idf_map,
                floor=0.8,
                ceil=1.2
            )
        except Exception as e:
            print(f"Case boosting failed for {nutrient}: {e}")
    
    # Combine everything
    final_log_odds = math.log(prior_odds) + log_lr_sum + math.log(boost_factor)
    final_odds = math.exp(final_log_odds)
    raw_prob = final_odds / (1.0 + final_odds)
    
    print(f"Final calculation - Boost: {boost_factor}, Final log odds: {final_log_odds}")
    print(f"Raw probability before capping: {raw_prob}")
    
    # Determine capping and rationale (adjust bounds for OOD scenarios)
    capping_applied = False
    capping_rationale = None
    uncertainty_mode = is_ood
    
    if uncertainty_mode:
        # OOD/low-evidence mode: use wider, more conservative bounds
        min_cap, max_cap = 0.05, 0.40  # 5%-40% range for uncertain scenarios
        confidence_level = "low"
    else:
        # Standard mode: normal screening bounds
        min_cap, max_cap = 0.01, 0.60  # 1%-60% range for confident scenarios  
        confidence_level = "standard"
    
    if raw_prob < min_cap:
        capping_applied = True
        capping_rationale = f"Probability floored at {min_cap:.0%} ({confidence_level} confidence mode)"
        final_prob = min_cap
    elif raw_prob > max_cap:
        capping_applied = True
        if uncertainty_mode:
            capping_rationale = f"Probability capped at {max_cap:.0%} due to insufficient evidence - consider additional assessment"
        else:
            capping_rationale = f"Probability capped at {max_cap:.0%} for screening context - values >80% reserved for diagnostic testing"
        final_prob = max_cap
    else:
        final_prob = raw_prob
    
    print(f"Final probability after capping: {final_prob}")
    if capping_applied:
        print(f"Capping applied: {capping_rationale}")
    print("=== END DEBUG ===\n")
    
    return {
        "deficiency_probability": final_prob,
        "details": {
            "prior": prior,
            "lr_matches": lr_result.get("matches", []),
            "log_lr_sum": log_lr_sum,
            "boost_factor": boost_factor,
            "raw_probability": raw_prob,
            "screening_probability": final_prob,
            "capping_applied": capping_applied,
            "capping_rationale": capping_rationale,
            "final_probability": final_prob,  # Keep for backward compatibility
            "weight_score": weight_score,
            "suppression_score": supp_score,
            "cross_score": cross_score,
            "amplifier_score": amp_score,
            # OOD detection and uncertainty metrics
            "confidence_level": confidence_level,
            "uncertainty_mode": uncertainty_mode,
            "token_coverage": token_coverage,
            "total_tokens": total_tokens,
            "matched_tokens": matched_tokens,
            "ood_detected": is_ood,
            "ood_reason": ood_reason,
        }
    }


def _apply_weighted_conditions(tokens: List[str], weighted_conditions: Dict[str, float]) -> float:
    """Apply weights from backend Weighted Conditions."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for condition, weight in weighted_conditions.items():
        condition_norm = norm_token(condition)
        if condition_norm in token_set:
            score += math.log(max(weight, 0.01))
    
    return score


def _apply_weighted_conditions_filtered(tokens: List[str], weighted_conditions: Dict[str, float], lr_tokens: Set[str]) -> float:
    """Apply weights from backend Weighted Conditions, excluding tokens already in LR maps."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for condition, weight in weighted_conditions.items():
        condition_norm = norm_token(condition)
        # Skip if this token is already handled by LR map to avoid double-counting
        if condition_norm in token_set and condition_norm not in lr_tokens:
            score += math.log(max(weight, 0.01))
    
    return score


def _apply_suppressions(tokens: List[str], suppression_conditions: Dict[str, float]) -> float:
    """Apply suppressions from backend Suppression Conditions."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for condition, weight in suppression_conditions.items():
        condition_norm = norm_token(condition)
        if condition_norm in token_set:
            score += math.log(max(weight, 0.01))
    
    return score


def _apply_suppressions_filtered(tokens: List[str], suppression_conditions: Dict[str, float], lr_tokens: Set[str]) -> float:
    """Apply suppressions from backend Suppression Conditions, excluding tokens already in LR maps."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for condition, weight in suppression_conditions.items():
        condition_norm = norm_token(condition)
        # Skip if this token is already handled by LR map to avoid double-counting
        if condition_norm in token_set and condition_norm not in lr_tokens:
            score += math.log(max(weight, 0.01))
    
    return score


def _apply_cross_weights(tokens: List[str], cross_weights: Dict[str, float]) -> float:
    """Apply cross-interaction weights."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for pair, weight in cross_weights.items():
        if "|" in pair:
            token_a, token_b = pair.split("|", 1)
            token_a_norm = norm_token(token_a)
            token_b_norm = norm_token(token_b)
            
            if token_a_norm in token_set and token_b_norm in token_set:
                score += math.log(max(weight, 0.01))
    
    return score


def _apply_cross_amplifiers(tokens: List[str], cross_amplifiers: Dict[str, float]) -> float:
    """Apply cross-amplification effects."""
    score = 0.0
    token_set = {norm_token(t) for t in tokens}
    
    for pair, weight in cross_amplifiers.items():
        if "|" in pair:
            token_a, token_b = pair.split("|", 1)
            token_a_norm = norm_token(token_a)
            token_b_norm = norm_token(token_b)
            
            if token_a_norm in token_set and token_b_norm in token_set:
                score += math.log(max(weight, 0.01))
    
    return score


def score_all_nutrients(
    user_answers: Dict[str, Any],
    context: Dict[str, Any],
    nutrients: List[str] = ["Iron", "Zinc"]
) -> Dict[str, Any]:
    """
    Score all requested nutrients from user answers.
    Returns results dict with scores for each nutrient.
    """
    # Convert answers to tokens
    user_tokens = answers_to_tokens(user_answers)
    
    # Extract basic demographics for priors
    user_demo = {
        "sex": user_answers.get("biological_sex"),
        "age": user_answers.get("age"),
    }
    
    results = {}
    
    for nutrient in nutrients:
        try:
            result = score_single_nutrient(nutrient, user_tokens, context, user_demo)
            results[nutrient] = result
        except Exception as e:
            print(f"Error scoring {nutrient}: {e}")
            results[nutrient] = {
                "deficiency_probability": 0.1,
                "details": {"error": str(e)}
            }
    
    return {
        "scores": results,
        "user_tokens": user_tokens,
        "processed_answers": len(user_answers),
    }