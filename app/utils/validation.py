# app/utils/validation.py
# ========================
from typing import Dict, List, Set, Tuple, Any
import json
import os
from .settings import IRON_LR_PATH, ZINC_LR_PATH, BACKEND_PATH

# Allowed token prefixes for clinical nutritional deficiency screening
ALLOWED_TOKEN_PREFIXES = {
    # Demographics
    "biological_sex_",
    "age_",
    
    # Menstrual factors
    "menses_flow_",
    "menses_duration_",
    "menstrual_cycle_",
    "postpartum_",
    "pregnancy_status_",
    "lactation_",
    
    # Dietary patterns
    "diet_type_",
    "diet_pattern_",
    "red_meat_frequency_",
    "fish_frequency_",
    "favorite_foods_",
    "fruit_frequency_",
    "fruit_intake_",
    "bread_consumption_",
    "oyster_consumption_",
    "shellfish_consumption_",
    "diet_high_",
    "coffee_tea_",
    
    # Absorption factors
    "tea_with_meals_",
    "tea_within_1h_",
    "vit_c_pairing_",
    "iron_with_vitc_",
    "supplement_timing_",
    
    # Medical conditions
    "gi_bleed_history_",
    "blood_donation_",
    "chronic_diarrhea_",
    "celiac_or_ibd_",
    "ppi_use_",
    "ppi_antacid_",
    
    # Supplements (specific forms)
    "supplement_iron",
    "supplement_zinc",
    "supplement_multivitamin",
    "supplement_calcium_",
    "supplement_high_dose_",
    
    # Lifestyle factors
    "exercise_level_",
    "stress_level_",
    "alcohol_use_",
    "lifestyle_",
    "economic_status_",
    "region_",
    
    # Physical symptoms and health status
    "physical_discomforts_",
    "immune_health_",
    "taste_smell_",
    
    # Special dietary factors
    "phytate_rich_diet_",
    "cooking_method_",
}

def validate_token_prefix(token: str) -> bool:
    """Check if a token has an allowed prefix."""
    return any(token.startswith(prefix) for prefix in ALLOWED_TOKEN_PREFIXES)

def validate_lr_table_tokens(file_path: str, nutrient_name: str) -> Tuple[bool, List[str]]:
    """
    Validate tokens in an LR table file.
    
    Returns:
        (is_valid, list_of_invalid_tokens)
    """
    if not os.path.exists(file_path):
        return True, []  # Missing file is handled elsewhere
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        invalid_tokens = []
        for token in data.keys():
            if not validate_token_prefix(token):
                invalid_tokens.append(token)
        
        return len(invalid_tokens) == 0, invalid_tokens
    
    except (json.JSONDecodeError, FileNotFoundError):
        return False, [f"Error reading {file_path}"]

def validate_backend_tokens(file_path: str) -> Tuple[bool, List[str]]:
    """
    Validate tokens in the backend JSON file.
    
    Returns:
        (is_valid, list_of_invalid_tokens)
    """
    if not os.path.exists(file_path):
        return True, []  # Missing file is handled elsewhere
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        invalid_tokens = []
        
        if isinstance(data, list):
            for entry in data:
                # Check Weighted Conditions
                weighted = entry.get("Weighted Conditions", {})
                for token in weighted.keys():
                    if not validate_token_prefix(token):
                        invalid_tokens.append(f"Weighted: {token}")
                
                # Check Suppression Conditions  
                suppressions = entry.get("Suppression Conditions", {})
                for token in suppressions.keys():
                    if not validate_token_prefix(token):
                        invalid_tokens.append(f"Suppression: {token}")
                
                # Check Cross Suppressions
                cross_suppressions = entry.get("Cross Suppressions", {})
                for trigger, targets in cross_suppressions.items():
                    if not validate_token_prefix(trigger):
                        invalid_tokens.append(f"Cross Suppression trigger: {trigger}")
                    if isinstance(targets, dict):
                        for target in targets.keys():
                            if not validate_token_prefix(target):
                                invalid_tokens.append(f"Cross Suppression target: {target}")
                
                # Check Cross Amplifiers
                cross_amplifiers = entry.get("Cross Amplifiers", {})
                for trigger, targets in cross_amplifiers.items():
                    if not validate_token_prefix(trigger):
                        invalid_tokens.append(f"Cross Amplifier trigger: {trigger}")
                    if isinstance(targets, dict):
                        for target in targets.keys():
                            if not validate_token_prefix(target):
                                invalid_tokens.append(f"Cross Amplifier target: {target}")
        
        return len(invalid_tokens) == 0, invalid_tokens
    
    except (json.JSONDecodeError, FileNotFoundError):
        return False, [f"Error reading {file_path}"]

def startup_schema_validation() -> Dict[str, Any]:
    """
    Perform comprehensive startup validation of all configuration files.
    
    Returns:
        validation_report: Dict with validation results and any issues found
    """
    report = {
        "overall_valid": True,
        "files_checked": [],
        "validation_errors": [],
        "warnings": []
    }
    
    # Validate Iron LR table
    iron_valid, iron_errors = validate_lr_table_tokens(IRON_LR_PATH, "Iron")
    report["files_checked"].append(f"Iron LR table: {IRON_LR_PATH}")
    if not iron_valid:
        report["overall_valid"] = False
        report["validation_errors"].extend([f"Iron LR: {err}" for err in iron_errors])
    
    # Validate Zinc LR table
    zinc_valid, zinc_errors = validate_lr_table_tokens(ZINC_LR_PATH, "Zinc")
    report["files_checked"].append(f"Zinc LR table: {ZINC_LR_PATH}")
    if not zinc_valid:
        report["overall_valid"] = False
        report["validation_errors"].extend([f"Zinc LR: {err}" for err in zinc_errors])
    
    # Validate Backend JSON
    backend_valid, backend_errors = validate_backend_tokens(BACKEND_PATH)
    report["files_checked"].append(f"Backend configuration: {BACKEND_PATH}")
    if not backend_valid:
        report["overall_valid"] = False
        report["validation_errors"].extend([f"Backend: {err}" for err in backend_errors])
    
    # Additional checks
    if report["overall_valid"]:
        report["warnings"].append("All token prefixes validated successfully")
    else:
        report["warnings"].append(f"Found {len(report['validation_errors'])} validation errors")
    
    return report

def print_validation_report(report: Dict[str, Any]) -> None:
    """Pretty print the validation report."""
    print("🔍 FreshPath Schema Validation Report")
    print("=" * 40)
    
    print(f"Overall Status: {'✅ VALID' if report['overall_valid'] else '❌ INVALID'}")
    print(f"Files Checked: {len(report['files_checked'])}")
    
    if report['validation_errors']:
        print(f"\n❌ Validation Errors ({len(report['validation_errors'])}):")
        for error in report['validation_errors']:
            print(f"   • {error}")
    
    if report['warnings']:
        print(f"\n⚠️  Warnings:")
        for warning in report['warnings']:
            print(f"   • {warning}")
    
    print(f"\nFiles Validated:")
    for file_info in report['files_checked']:
        print(f"   • {file_info}")