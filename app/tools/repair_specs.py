# tools/repair_specs.py
import json, os, sys
sys.path.append('..')
from utils.settings import IRON_LR_PATH, ZINC_LR_PATH, DEMOGRAPHIC_LRS_MODE

DEMO_PREFIXES = ("biological_sex_", "age_")

def normalize_lr_file(path: str):
    if not os.path.exists(path):
        print(f"skip (missing): {path}")
        return
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    changed = False
    out = {}
    for k, v in (data or {}).items():
        if DEMOGRAPHIC_LRS_MODE == "ignore" and k.startswith(DEMO_PREFIXES):
            out[k] = 1.0
            changed = True
            continue

        if isinstance(v, (int, float)):
            out[k] = float(v)
        elif isinstance(v, dict):
            obj = dict(v)
            if "lr_pos" not in obj:
                if "sensitivity" in obj and "specificity" in obj:
                    sens = max(min(float(obj["sensitivity"]), 1 - 1e-9), 1e-9)
                    spec = max(min(float(obj["specificity"]), 1 - 1e-9), 1e-9)
                    obj["lr_pos"] = sens / (1 - spec)
                else:
                    obj["lr_pos"] = 1.0
                changed = True
            out[k] = obj
        else:
            out[k] = 1.0
            changed = True

    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
        print(f"normalized: {path}")
    else:
        print(f"ok: {path}")

if __name__ == "__main__":
    normalize_lr_file(IRON_LR_PATH)
    normalize_lr_file(ZINC_LR_PATH)