# app/utils/settings.py
# =====================

# --- Math knobs ---
DEFAULT_LR_SHRINK = 0.60      # shrinkage in LOG space
LOG_LR_CAP        = 6.0        # |log(LR)| cap (tempering)
SCREENING_CAP     = 0.60       # product/display cap (not a clinical rule)

# --- Demographics handling ---
# 'ignore' => ignore sex/age LRs because priors already stratified
# 'use'    => allow sex/age LRs (only if priors are NOT stratified)
DEMOGRAPHIC_LRS_MODE = "ignore"   # "ignore" | "use"

# --- Backend weights & overrides ---
USE_BACKEND_WEIGHTS    = True     # include "Weighted Conditions"
# How to combine backend with LR table for the SAME token:
# 'augment_only' => add backend weight only if token NOT in LR table
# 'multiply'     => multiply backend*LR when both exist (use carefully)
BACKEND_COMBINE_MODE   = "augment_only"   # "augment_only" | "multiply"

USE_CONTEXT_OVERRIDES  = True     # apply cross amplifiers/suppressors that depend on other tokens

# --- Suppressions ---
# Apply per-token suppressors (from suppression_index.json and backend)
APPLY_PER_TOKEN_SUPPRESSIONS = True

# --- Group correlation caps ---
ENABLE_GROUP_CAPS = True
GROUP_CAPS = {
    "Iron": {
        "menstrual_flow": {
            "members": ["menses_flow_heavy"],
            "max_lr": 2.5
        },
        "menstrual_duration": {
            "members": ["menses_duration_days_7plus"],
            "max_lr": 2.5
        },
        "menstrual_combined": {
            "members": ["menses_flow_heavy", "menses_duration_days_7plus"],
            "max_lr": 4.0
        },
        "phytate_group": {
            "members": ["phytate_rich_diet_daily", "diet_type_vegetarian_diet"],
            "max_lr": 3.0
        }
    },
    "Zinc": {
        "seafood_group": {
            "members": ["oyster_consumption_often", "shellfish_consumption_often"],
            "max_lr": 2.5
        }
    }
}

# --- Canonical data paths (adjust if needed) ---
IRON_LR_PATH     = "iron_lr.json"
ZINC_LR_PATH     = "zinc_lr.json"
SUPPRESSION_PATH = "suppression_index.json"
BACKEND_PATH     = "freshpath_deficiency_backend.json"  # UX/config with weights & cross rules

# Optional datasets (tests/demos)
IRON_DATASET_PATH = "iron_database.json"