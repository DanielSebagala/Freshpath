import re
from difflib import SequenceMatcher

# === 🔄 Alias map for standardizing synonyms and variants ===
alias_map = {
    # Discomforts
    "cold hands": "cold_hands_and_feet",
    "cold feet": "cold_hands_and_feet",
    "weak nails": "brittle_nails",
    "nail splitting": "brittle_nails",
    "muscle soreness": "muscle_weakness",
    "tired": "fatigue",
    "exhausted": "fatigue",

    # Diet
    "no fish": "low_seafood_intake",
    "low fish consumption": "low_seafood_intake",
    "plant-based": "vegetarian_diet",
    "vegan": "vegan_diet",

    # Region
    "urban area": "urban",
    "rural area": "rural",

    # Pregnancy
    "pregnant": "pregnancy",
    "expecting": "pregnancy",

    # Cravings
    "ice craving": "ice",
    "crave ice": "ice",
    "chocolate craving": "chocolate"
}

# === 🎯 Field name aliases for improved tokenization ===
FIELD_ALIASES = {
    # field name aliases → canonical keys your vectorizer expects
    "menstrual_clots": "hmb_clots",
    "periods_per_year": "cycles_per_year", 
    "celiac_disease": "celiac_or_ibd",
    "recent_blood_donation": "blood_donation_12mo",
    "vitamin_c_with_iron": "iron_with_vitc",
}

VALUE_NORMALIZE = {
    "very_heavy": "heavy",
    "yes": "yes",
    "no": "no",
}


def apply_alias(val):
    """
    Map a string value to its alias, if defined; otherwise return lowercased, stripped val.
    """
    if not isinstance(val, str):
        return val
    key = val.strip().lower()
    return alias_map.get(key, key)


def bucket_age(age: int) -> str:
    """
    Convert numeric age into an age bucket string.
    """
    if age is None:
        return ""
    if age < 18:
        return "Child"
    elif age < 30:
        return "Young adult"
    elif age < 50:
        return "Adult"
    elif age < 65:
        return "Older adult"
    else:
        return "Senior"


def calculate_bmi(height_str: str, weight_str: str) -> str:
    """
    Calculate BMI category from given height and weight strings.
    Supported height formats: "170 cm" or "5 ft 8 in" or "5'8".
    Supported weight formats: "70 kg" or "154 lb".
    Returns BMI category: Underweight, Normal weight, Overweight, Obese.
    """
    try:
        # Extract height
        h = height_str.lower()
        if "cm" in h:
            height_m = float(re.findall(r"[\d.]+", h)[0]) / 100
        else:
            # Parse feet and inches
            nums = re.findall(r"\d+", h)
            ft = int(nums[0]) if len(nums) > 0 else 0
            inch = int(nums[1]) if len(nums) > 1 else 0
            height_m = (ft * 12 + inch) * 0.0254

        # Extract weight
        w = weight_str.lower()
        weight_kg = float(re.findall(r"[\d.]+", w)[0])
        if "lb" in w:
            weight_kg *= 0.453592

        bmi = weight_kg / (height_m ** 2)
        if bmi >= 30:
            return "Obese"
        elif bmi >= 25:
            return "Overweight"
        elif bmi < 18.5:
            return "Underweight"
        else:
            return "Normal weight"
    except Exception:
        return ""


def to_list(field) -> list:
    """
    Normalize a comma/semicolon/slash-separated string into a list of lowercase trimmed strings.
    Returns empty list if field is not a non-empty string.
    """
    if not field or not isinstance(field, str):
        return []
    parts = re.split(r"[;,/]", field)
    return [p.strip().lower() for p in parts if p.strip()]


def fuzzy_match(user_val, target_val) -> bool:
    """
    Perform fuzzy matching between a user value and a target value.
    Returns True if they are identical or high similarity (>0.85).
    """
    if not user_val or not target_val:
        return False

    # Compare list items recursively
    if isinstance(user_val, list):
        return any(fuzzy_match(item, target_val) for item in user_val)

    s1 = str(user_val).strip().lower()
    s2 = target_val.strip().lower()
    if s1 == s2:
        return True
    if len(s1) < 3 or len(s2) < 3:
        return False
    return SequenceMatcher(None, s1, s2).ratio() > 0.85


def normalize_condition_key(category, value):
    """Standardize a condition key like ('diet_type', 'vegetarian_diet') -> 'diet_type_vegetarian_diet'"""
    return f"{category}_{value}".lower()



def clean_answers(answers: dict) -> dict:
    """
    Main entry point: normalize user survey answers into standardized keys and values.

    - Lowercases keys and replaces spaces with underscores.
    - Skips identifier fields (first_name, last_name, email).
    - Buckets age into categories.
    - Passes through height/weight for BMI calculation.
    - Normalizes multi-select fields into lists, applying alias mapping.
    - Derives weight_status if both height and weight are provided.

    Returns a dict of cleaned fields.
    """
    result = {}
    for k, v in answers.items():
        key = k.lower().replace(" ", "_")

        # Skip identifiers
        if key in {"first_name", "last_name", "email"}:
            continue

        # Age handling
        if key == "age":
            if isinstance(v, int):
                result["age"] = bucket_age(v)
            elif isinstance(v, str) and "–" in v:
                try:
                    start = int(v.split("–")[0].strip())
                    result["age"] = bucket_age(start)
                except ValueError:
                    pass
            continue

        # Height/weight passthrough
        if key in {"height", "weight"} and isinstance(v, str):
            result[key] = v
            continue

        # Multi-select normalization
        multi_keys = {
            "chronic_diseases", "physical_discomforts", "favorite_foods",
            "cravings", "supplement_use", "nutrientguess", "medication_use",
            "mental_health", "region", "pregnancy_status", "immune_health",
            "dental_health", "digestive_issues", "blood_glucose",
            "eye_health", "hair_nail_health"
        }
        if key in multi_keys:
            # Handle both list inputs and delimited strings
            if isinstance(v, list):
                raw_vals = v
            else:
                raw_vals = to_list(v)
            # Apply alias mapping to each entry
            cleaned_vals = [apply_alias(item) for item in raw_vals]
            result[key] = cleaned_vals
            continue

        # Default normalization
        if isinstance(v, str):
            result[key] = apply_alias(v)
        else:
            result[key] = v

    # Derive BMI-based weight status
    if "height" in result and "weight" in result:
        result["weight_status"] = calculate_bmi(result["height"], result["weight"])

    return result


def normalize_inputs(d):
    """
    Normalize input dictionary to match expected canonical keys and values.
    
    Args:
        d: Input dictionary from user profile
        
    Returns:
        Normalized dictionary with canonical keys and values
    """
    out = {}
    for k, v in (d or {}).items():
        k2 = FIELD_ALIASES.get(k, k)
        v2 = VALUE_NORMALIZE.get(str(v).strip().lower(), v)
        out[k2] = v2
    return out