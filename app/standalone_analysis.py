#!/usr/bin/env python3
"""
Standalone FreshPath Analysis Script
Callable from Node.js to run sophisticated Bayesian nutritional analysis
"""

import sys
import os
import json
import argparse
from typing import Dict, Any

# Setup paths for imports
app_dir = os.path.dirname(os.path.abspath(__file__))
utils_dir = os.path.join(app_dir, 'utils')
sys.path.insert(0, app_dir)
sys.path.insert(0, utils_dir)

# Change working directory to utils to fix relative imports
original_cwd = os.getcwd()
os.chdir(utils_dir)

# Import the sophisticated analysis system
try:
    from scoring import score_all_nutrients
    from context import build_context
    from data_cleaning import clean_answers  
    from vectorize import answers_to_tokens
except ImportError as e:
    print(f"Error importing analysis modules: {e}", file=sys.stderr)
    sys.exit(1)
finally:
    # Restore original working directory
    os.chdir(original_cwd)

def run_analysis(quiz_answers: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run sophisticated Bayesian analysis using the full JSON configuration system.
    
    Args:
        quiz_answers: Dictionary of quiz responses from frontend
        
    Returns:
        Dictionary with analysis results matching expected format
    """
    try:
        # Build analysis context (loads all JSON configs, LRs, etc.)
        app_root = os.path.dirname(os.path.abspath(__file__))
        context = build_context(
            app_root=app_root,
            nutrients=["Iron", "Zinc"]  # Beta version focuses on Iron and Zinc
        )
        
        # Clean and normalize answers
        cleaned_answers = clean_answers(quiz_answers)
        
        # Convert to tokens for analysis
        user_tokens = answers_to_tokens(cleaned_answers)
        
        # Run sophisticated scoring with Bayesian probability, LRs, suppressions, etc.
        results = score_all_nutrients(
            cleaned_answers,
            context,
            nutrients=["Iron", "Zinc"]
        )
        
        # Transform results to match expected frontend format
        analysis_results = {
            "scores": {},
            "metadata": {
                "analysis_version": "sophisticated_bayesian_v1.0",
                "method": "LR_weighted_conditions_suppressions_cross_interactions",
                "user_tokens": user_tokens[:10],  # First 10 tokens for debugging
                "total_tokens": len(user_tokens)
            }
        }
        
        # Process each nutrient result
        for nutrient, result in results.get("scores", {}).items():
            prob = result.get("deficiency_probability", 0.0)
            details = result.get("details", {})
            
            # Generate risk level based on probability
            if prob > 0.7:
                risk_level = "High"
                emoji = "🔴"
            elif prob > 0.4:
                risk_level = "Moderate"
                emoji = "🟡"
            elif prob > 0.2:
                risk_level = "Low-Moderate"
                emoji = "🟠"
            else:
                risk_level = "Low"
                emoji = "🟢"
            
            # Get sophisticated analysis details
            lr_matches = details.get("lr_matches", [])
            weight_score = details.get("weight_score", 0)
            suppression_score = details.get("suppression_score", 0)
            cross_score = details.get("cross_score", 0)
            amplifier_score = details.get("amplifier_score", 0)
            
            # Generate risk factors from LR matches and weights
            risk_factors = []
            if lr_matches:
                for match in lr_matches[:5]:  # Top 5 matches
                    factor_name = match.get("token", "").replace("_", " ").title()
                    if factor_name:
                        risk_factors.append(factor_name)
            
            # Generate recommendations based on nutrient and probability
            recommendations = _generate_recommendations(nutrient, prob, risk_factors)
            
            analysis_results["scores"][nutrient] = {
                "deficiency_probability": round(prob, 3),
                "risk_level": risk_level,
                "emoji": emoji,
                "risk_factors": risk_factors,
                "recommendations": recommendations,
                "bayesian_details": {
                    "prior": details.get("prior", 0),
                    "likelihood_ratio_sum": details.get("log_lr_sum", 0),
                    "weight_score": weight_score,
                    "suppression_score": suppression_score,
                    "cross_interaction_score": cross_score,
                    "amplifier_score": amplifier_score,
                    "boost_factor": details.get("boost_factor", 1.0)
                }
            }
        
        return analysis_results
        
    except Exception as e:
        # Return error in expected format
        return {
            "success": False,
            "error": str(e),
            "scores": {},
            "metadata": {
                "analysis_version": "error",
                "error_details": str(e)
            }
        }

def _generate_recommendations(nutrient: str, probability: float, risk_factors: list) -> list:
    """Generate personalized recommendations based on analysis."""
    
    recommendations = []
    
    if nutrient.lower() == "iron":
        if probability > 0.6:
            recommendations.extend([
                "🩸 Consider laboratory testing for iron levels (serum ferritin, transferrin)",
                "🥩 Include heme iron sources: lean red meat, poultry, fish",
                "🌱 Plant-based iron: lentils, spinach, quinoa, fortified cereals",
                "🍊 Enhance absorption: pair iron foods with vitamin C (citrus, berries)"
            ])
        elif probability > 0.3:
            recommendations.extend([
                "🥬 Include iron-rich plant foods: dark leafy greens, legumes",
                "☕ Avoid tea/coffee with iron-rich meals (reduces absorption)",
                "🍊 Pair iron foods with vitamin C sources for better absorption"
            ])
        else:
            recommendations.extend([
                "✅ Maintain current iron intake levels",
                "🥗 Continue balanced diet with iron-rich foods"
            ])
            
    elif nutrient.lower() == "zinc":
        if probability > 0.6:
            recommendations.extend([
                "🧪 Consider zinc status testing if symptoms persist",
                "🌰 Include zinc-rich foods: pumpkin seeds, cashews, chickpeas",
                "🦪 Seafood sources: oysters (highest zinc), crab, lobster",
                "💊 Consider zinc supplementation (10-15mg daily) with healthcare guidance"
            ])
        elif probability > 0.3:
            recommendations.extend([
                "🌾 Soak grains/legumes to reduce phytates (improves zinc absorption)",
                "🥜 Regular nuts and seeds: pumpkin seeds, sesame seeds, cashews",
                "🥩 Include moderate amounts of meat/poultry for bioavailable zinc"
            ])
        else:
            recommendations.extend([
                "✅ Current zinc intake appears adequate",
                "🌰 Continue including nuts and seeds in your diet"
            ])
    
    return recommendations

def main():
    """Main entry point for command line usage."""
    parser = argparse.ArgumentParser(description="Run FreshPath Nutritional Analysis")
    parser.add_argument("--json", required=True, help="JSON string of quiz answers")
    args = parser.parse_args()
    
    try:
        quiz_answers = json.loads(args.json)
        results = run_analysis(quiz_answers)
        print(json.dumps(results, indent=2))
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}), file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": f"Analysis failed: {e}"}), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()