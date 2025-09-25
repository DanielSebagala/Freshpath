#!/usr/bin/env python3
"""
Local scoring runner for FreshPath backend.
Provides a simple command-line interface for testing nutritional analysis.
"""

import json
import os
import sys
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def main():
    """Run local scoring test."""
    try:
        # Import after path setup
        from utils.scoring import score_all_nutrients
        from utils.context import build_context
        from utils.data_cleaning import clean_answers
        
        print("🔬 FreshPath Local Scoring Test")
        print("=" * 40)
        
        # Build context
        app_root = str(current_dir)
        print(f"Loading context from: {app_root}")
        
        context = build_context(
            app_root=app_root,
            nutrients=["Iron", "Zinc"]
        )
        
        print("✅ Context loaded successfully")
        print(f"   Deficiencies: {len(context.get('deficiencies', []))}")
        print(f"   Vocabulary: {len(context.get('vocab', {}))}")
        
        # Sample test case
        test_answers = {
            "age": 25,
            "biological_sex": "female", 
            "diet_type": "vegetarian_diet",
            "red_meat_frequency": "never",
            "menses_flow": "heavy",
            "physical_discomforts": ["fatigue", "cold_hands_and_feet"],
            "tea_with_meals": "daily"
        }
        
        print(f"\n📝 Testing with sample answers:")
        for k, v in test_answers.items():
            print(f"   {k}: {v}")
        
        # Clean and score
        cleaned = clean_answers(test_answers)
        results = score_all_nutrients(cleaned, context)
        
        print(f"\n📊 Results:")
        for nutrient, result in results.get("scores", {}).items():
            prob = result.get("deficiency_probability", 0)
            print(f"   {nutrient}: {prob:.1%} deficiency probability")
            
            # Show key factors
            details = result.get("details", {})
            matches = details.get("lr_matches", [])
            if matches:
                print(f"      Key factors:")
                for match in matches[:3]:
                    token = match.get("token", "")
                    lr = match.get("lr", 1.0)
                    print(f"        - {token}: {lr:.2f}x")
        
        print(f"\n✅ Local scoring test completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())