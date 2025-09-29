# app/utils/context.py
# ====================
import json, os
import yaml
from typing import Dict, Any
from .settings import (
    IRON_LR_PATH, ZINC_LR_PATH, SUPPRESSION_PATH, BACKEND_PATH,
    DEMOGRAPHIC_LRS_MODE, USE_BACKEND_WEIGHTS, USE_CONTEXT_OVERRIDES
)

def _load_json(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _neutralize_demographic_entries(table: Dict[str, Any]) -> Dict[str, Any]:
    if DEMOGRAPHIC_LRS_MODE != "ignore":
        return table
    out: Dict[str, Any] = {}
    for k, v in (table or {}).items():
        if k.startswith(("biological_sex_", "age_")):
            out[k] = 1.0 if isinstance(v, (int, float)) else {"lr_pos": 1.0, "lr_neg": 1.0}
        else:
            out[k] = v
    return out

def _as_scalar_lr(table: Dict[str, Any]) -> Dict[str, float]:
    """Extract a scalar LR per token (prefer dict['lr_pos'] if present)."""
    out: Dict[str, float] = {}
    for k, v in (table or {}).items():
        if isinstance(v, (int, float)):
            out[k] = float(v)
        elif isinstance(v, dict):
            out[k] = float(v.get("lr_pos", 1.0))
        else:
            out[k] = 1.0
    return out

def _extract_backend(nutrient_block: Dict[str, Any]) -> Dict[str, Any]:
    if not nutrient_block:
        return {"weights": {}, "suppressors": {}, "overrides": {}}
    weights      = nutrient_block.get("Weighted Conditions")     or {}
    suppressors  = nutrient_block.get("Suppression Conditions")  or {}
    x_sup        = nutrient_block.get("Cross Suppressions")      or {}
    x_amp        = nutrient_block.get("Cross Amplifiers")        or {}

    # Cross Suppressions/Amplifiers format: 
    # Old: {"trigger1|trigger2": multiplier}
    # New: {"trigger": {"target1": multiplier1, "target2": multiplier2}}
    # Convert to overrides format: {"target": {"trigger": multiplier}}
    overrides: Dict[str, Dict[str, float]] = {}
    
    for trigger_combo, mult in x_sup.items():
        if isinstance(mult, dict):
            # New nested format: trigger -> {target: multiplier}
            for target, multiplier in mult.items():
                overrides.setdefault(target, {})[trigger_combo] = float(multiplier)
        else:
            # Old format: treat the entire combo as a single trigger
            overrides.setdefault(trigger_combo, {})[trigger_combo] = float(mult)
    
    for trigger_combo, mult in x_amp.items():
        if isinstance(mult, dict):
            # New nested format: trigger -> {target: multiplier}  
            for target, multiplier in mult.items():
                overrides.setdefault(target, {})[trigger_combo] = float(multiplier)
        else:
            # Old format: treat the entire combo as a single trigger
            overrides.setdefault(trigger_combo, {})[trigger_combo] = float(mult)

    return {
        "weights": {k: float(v) for k, v in weights.items()},
        "suppressors": {k: float(v) for k, v in suppressors.items()},
        "overrides": overrides
    }

def _load_priors() -> dict:
    path = "priors.yaml"
    if not os.path.exists(path):
        return {"Iron": 0.025, "Zinc": 0.08}
    with open(path, "r", encoding="utf-8") as f:
        y = yaml.safe_load(f) or {}
    out = {}
    p = (y.get("priors") or {})
    # default + menstruating_female keys
    out["Iron"] = (p.get("Iron", {}).get("default", 0.025))
    out["Zinc"] = (p.get("Zinc", {}).get("default", 0.08))
    return out

def load_context(user_meta: Dict[str, Any] | None = None, validate_schema: bool = True) -> Dict[str, Any]:
    # Perform startup schema validation if requested
    if validate_schema:
        from .validation import startup_schema_validation
        validation_report = startup_schema_validation()
        if not validation_report["overall_valid"]:
            print("⚠️  Schema validation detected issues:")
            for error in validation_report["validation_errors"]:
                print(f"   • {error}")
            print("Continuing with context loading...")
    
    priors_all = _load_priors()
    menstruating = (user_meta or {}).get("menstruating_female")
    if menstruating:
        with open("priors.yaml", "r", encoding="utf-8") as f:
            y = yaml.safe_load(f)
            priors_all["Iron"] = y["priors"]["Iron"].get("menstruating_female", priors_all["Iron"])
            priors_all["Zinc"] = y["priors"]["Zinc"].get("menstruating_female", priors_all["Zinc"])
    priors = priors_all

    iron_lr_raw = _neutralize_demographic_entries(_load_json(IRON_LR_PATH))
    zinc_lr_raw = _neutralize_demographic_entries(_load_json(ZINC_LR_PATH))

    lr_tables = {
        "Iron": _as_scalar_lr(iron_lr_raw),
        "Zinc": _as_scalar_lr(zinc_lr_raw),
    }

    suppression_index = _load_json(SUPPRESSION_PATH) or {}
    
    # Handle backend JSON as array of deficiency objects
    backend_all = _load_json(BACKEND_PATH) or []
    if isinstance(backend_all, list):
        # Convert array to dictionary keyed by deficiency name
        backend_dict = {}
        for entry in backend_all:
            deficiency = entry.get("Deficiency")
            if deficiency:
                backend_dict[deficiency] = entry
    else:
        backend_dict = backend_all  # Already a dict
    
    backend = {
        "Iron": _extract_backend(backend_dict.get("Iron", {})),
        "Zinc": _extract_backend(backend_dict.get("Zinc", {})),
    } if (USE_BACKEND_WEIGHTS or USE_CONTEXT_OVERRIDES) else {"Iron": {}, "Zinc": {}}

    return {
        "priors": priors,
        "lr_tables": lr_tables,
        "suppression_index": suppression_index,
        "backend": backend,
    }