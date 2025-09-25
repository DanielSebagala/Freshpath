#!/usr/bin/env python3
"""
FreshPath Beta Runtime
Command-line interface for testing the nutritional analysis system.
"""

import json
import os
import sys
from typing import Dict, Any

# Add app directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from utils.scoring import score_all_nutrients
    from utils.context import build_context
    from utils.data_cleaning import clean_answers
    from utils.vectorize import answers_to_tokens
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all utility modules are in the utils/ directory")
    sys.exit(1)


def load_test_data():
    """Load sample test data for debugging."""
    return {
        "age": 28,
        "biological_sex": "female",
        "height": "165 cm",
        "weight": "60 kg",
        "diet_type": ["vegetarian_diet"],
        "red_meat_frequency": "never",
        "menses_flow": "heavy",
        "menses_duration_days": "7",
        "pregnancy_status": ["not_pregnant"],
        "exercise_frequency": "weekly",
        "chronic_diseases": ["none"],
        "physical_discomforts": ["fatigue", "cold_hands_and_feet"],
        "tea_with_meals": "daily",
        "supplement_use": ["none"],
    }


def main():
    """Main runtime function."""
    print("🥗 FreshPath Beta Runtime")
    print("=" * 50)
    
    # Initialize context
    print("Loading analysis context...")
    try:
        app_root = os.path.dirname(os.path.abspath(__file__))
        context = build_context(
            app_root=app_root,
            nutrients=["Iron", "Zinc"]
        )
        print(f"✓ Context loaded successfully")
        print(f"  - {len(context.get('deficiencies', []))} deficiency definitions")
        print(f"  - {len(context.get('vocab', {}))} vocabulary terms")
        print(f"  - LR maps: {list(context.get('lr_maps', {}).keys())}")
    except Exception as e:
        print(f"✗ Failed to load context: {e}")
        return 1
    
    # Load test data
    print("\nLoading test data...")
    test_answers = load_test_data()
    print(f"✓ Test data loaded: {len(test_answers)} fields")
    
    # Clean answers
    print("\nCleaning answers...")
    cleaned_answers = clean_answers(test_answers)
    print(f"✓ Answers cleaned: {len(cleaned_answers)} processed fields")
    
    # Convert to tokens
    print("\nTokenizing answers...")
    tokens = answers_to_tokens(cleaned_answers)
    print(f"✓ Generated {len(tokens)} tokens")
    print(f"  Sample tokens: {tokens[:5]}...")
    
    # Run analysis
    print("\nRunning nutritional analysis...")
    try:
        results = score_all_nutrients(
            cleaned_answers,
            context,
            nutrients=["Iron", "Zinc"]
        )
        print("✓ Analysis completed successfully")
        
        # Display results
        print("\n" + "=" * 50)
        print("ANALYSIS RESULTS")
        print("=" * 50)
        
        for nutrient, result in results.get("scores", {}).items():
            prob = result.get("deficiency_probability", 0)
            details = result.get("details", {})
            
            print(f"\n{nutrient} Deficiency Analysis:")
            print(f"  Probability: {prob:.1%}")
            print(f"  Prior: {details.get('prior', 0):.1%}")
            print(f"  LR Matches: {len(details.get('lr_matches', []))}")
            print(f"  Boost Factor: {details.get('boost_factor', 1.0):.2f}")
            
            # Show top LR matches
            matches = details.get('lr_matches', [])
            if matches:
                print(f"  Top matches:")
                for match in matches[:3]:
                    print(f"    - {match.get('token', '')}: LR={match.get('lr', 1.0):.2f}")
        
        print(f"\nProcessed {results.get('processed_answers', 0)} answer fields")
        print(f"Generated {len(results.get('user_tokens', []))} user tokens")
        
    except Exception as e:
        print(f"✗ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print("\n✓ Beta runtime completed successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())