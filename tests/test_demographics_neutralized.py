# tests/test_demographics_neutralized.py
import json
import pytest
from pathlib import Path

def test_demographics_neutralized_when_ignore_mode():
    """Ensure demographic tokens are neutralized to 1.0 when DEMOGRAPHIC_LRS_MODE='ignore'"""
    from app.utils.settings import DEMOGRAPHIC_LRS_MODE
    
    if DEMOGRAPHIC_LRS_MODE != "ignore":
        pytest.skip("Test only applies when DEMOGRAPHIC_LRS_MODE='ignore'")
    
    # Check iron_lr.json
    iron_path = Path("app/iron_lr.json")
    with open(iron_path, 'r') as f:
        iron_lr = json.load(f)
    
    # Check zinc_lr.json  
    zinc_path = Path("app/zinc_lr.json")
    with open(zinc_path, 'r') as f:
        zinc_lr = json.load(f)
    
    for name, data in [("iron", iron_lr), ("zinc", zinc_lr)]:
        for token, value in data.items():
            if token.startswith(("biological_sex_", "age_")):
                if isinstance(value, dict):
                    # Object format - check lr_pos
                    lr_pos = value.get("lr_pos", 1.0)
                    assert lr_pos == 1.0, f"{name}: {token} has lr_pos={lr_pos}, should be 1.0 when demographics ignored"
                elif isinstance(value, (int, float)):
                    # Scalar format
                    assert value == 1.0, f"{name}: {token} has value={value}, should be 1.0 when demographics ignored"

def test_provenance_annotations_present():
    """Ensure LR entries have provenance annotations"""
    
    # Check iron_lr.json
    with open("app/iron_lr.json", 'r') as f:
        iron_lr = json.load(f)
    
    # Check zinc_lr.json
    with open("app/zinc_lr.json", 'r') as f:
        zinc_lr = json.load(f)
    
    for name, data in [("iron", iron_lr), ("zinc", zinc_lr)]:
        object_entries = {k: v for k, v in data.items() if isinstance(v, dict)}
        
        # Should have at least some entries with provenance
        with_source = sum(1 for v in object_entries.values() if 'source' in v)
        with_reviewed = sum(1 for v in object_entries.values() if 'last_reviewed' in v)
        
        assert with_source > 0, f"{name}: No entries have 'source' field"
        assert with_reviewed > 0, f"{name}: No entries have 'last_reviewed' field"
        
        # Source field should be non-empty string
        for token, entry in object_entries.items():
            if 'source' in entry:
                assert isinstance(entry['source'], str), f"{name}: {token} source not string"
                assert len(entry['source'].strip()) > 0, f"{name}: {token} source empty"