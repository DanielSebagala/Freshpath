# app/aids_anal.py
"""
FreshPath Nutritional Deficiency Analysis API
Main FastAPI application for processing quiz results and returning nutritional analysis.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import os
import json
import logging

# Import our scoring utilities
try:
    from app.utils.scoring import score_all_nutrients
    from app.utils.context import build_context
    from app.utils.data_cleaning import clean_answers
except ImportError as e:
    print(f"Import error: {e}")
    # Fallback for development
    import sys
    sys.path.append(os.path.dirname(__file__))
    from utils.scoring import score_all_nutrients
    from utils.context import build_context
    from utils.data_cleaning import clean_answers

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="FreshPath Nutritional Analysis API",
    description="AI-powered nutritional deficiency screening and analysis",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global context - loaded once at startup
CONTEXT = None

@app.on_event("startup")
async def startup_event():
    """Initialize the analysis context on startup."""
    global CONTEXT
    try:
        app_root = os.path.dirname(os.path.abspath(__file__))
        CONTEXT = build_context(
            app_root=app_root,
            nutrients=["Iron", "Zinc"]  # Beta version focuses on Iron and Zinc
        )
        logger.info("Successfully loaded analysis context")
        logger.info(f"Backend loaded {len(CONTEXT.get('deficiencies', []))} deficiency definitions")
        logger.info(f"Vocabulary size: {len(CONTEXT.get('vocab', {}))}")
    except Exception as e:
        logger.error(f"Failed to initialize context: {e}")
        raise


# Pydantic models for API
class QuizAnswers(BaseModel):
    """Model for quiz answers from the frontend."""
    # Demographics
    age: Optional[Any] = None
    biological_sex: Optional[str] = None
    height: Optional[str] = None
    weight: Optional[str] = None
    
    # Diet and lifestyle
    diet_type: Optional[Any] = None
    red_meat_frequency: Optional[str] = None
    alcohol_use: Optional[str] = None
    exercise_frequency: Optional[str] = None
    
    # Health conditions and symptoms
    chronic_diseases: Optional[Any] = None
    physical_discomforts: Optional[Any] = None
    medication_use: Optional[Any] = None
    supplement_use: Optional[Any] = None
    
    # Iron-specific
    menses_flow: Optional[str] = None
    menses_duration_days: Optional[str] = None
    pregnancy_status: Optional[Any] = None
    postpartum_12mo: Optional[str] = None
    blood_donation_12mo: Optional[str] = None
    gi_bleed_history: Optional[str] = None
    tea_with_meals: Optional[str] = None
    ppi_use: Optional[str] = None
    celiac_or_ibd: Optional[str] = None
    
    # Zinc-specific
    oyster_consumption: Optional[str] = None
    chronic_diarrhea: Optional[str] = None
    lactation: Optional[str] = None
    phytate_rich_diet: Optional[str] = None
    
    # Additional fields - the model accepts any additional fields
    class Config:
        extra = "allow"


class AnalysisResponse(BaseModel):
    """Response model for nutritional analysis."""
    success: bool
    scores: Dict[str, Any]
    recommendations: Optional[Dict[str, Any]] = None
    user_tokens: Optional[List[str]] = None
    processed_answers: Optional[int] = None
    error: Optional[str] = None


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "FreshPath Nutritional Analysis API",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check with context status."""
    return {
        "status": "healthy",
        "context_loaded": CONTEXT is not None,
        "nutrients_supported": ["Iron", "Zinc"] if CONTEXT else [],
        "backend_definitions": len(CONTEXT.get("deficiencies", [])) if CONTEXT else 0
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_quiz(answers: QuizAnswers):
    """
    Main analysis endpoint - processes quiz answers and returns nutritional deficiency scores.
    """
    if CONTEXT is None:
        raise HTTPException(status_code=500, detail="Analysis context not initialized")
    
    try:
        # Convert Pydantic model to dict
        answers_dict = answers.dict()
        
        # Clean and normalize the answers
        cleaned_answers = clean_answers(answers_dict)
        
        # Run the analysis
        results = score_all_nutrients(
            cleaned_answers,
            CONTEXT,
            nutrients=["Iron", "Zinc"]
        )
        
        # Generate basic recommendations based on scores
        recommendations = _generate_recommendations(results.get("scores", {}))
        
        return AnalysisResponse(
            success=True,
            scores=results.get("scores", {}),
            recommendations=recommendations,
            user_tokens=results.get("user_tokens", []),
            processed_answers=results.get("processed_answers", 0)
        )
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return AnalysisResponse(
            success=False,
            scores={},
            error=str(e)
        )


def _generate_recommendations(scores: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate basic recommendations based on deficiency scores.
    This is a simplified version for the beta - would be expanded in production.
    """
    recommendations = {}
    
    for nutrient, result in scores.items():
        prob = result.get("deficiency_probability", 0)
        
        if prob > 0.7:
            risk_level = "High"
            message = f"High likelihood of {nutrient} deficiency. Consider consulting a healthcare provider for testing and treatment."
        elif prob > 0.4:
            risk_level = "Moderate"
            message = f"Moderate likelihood of {nutrient} deficiency. Consider dietary changes and monitoring symptoms."
        elif prob > 0.2:
            risk_level = "Low-Moderate"
            message = f"Some indicators suggest possible {nutrient} deficiency. Monitor symptoms and consider prevention strategies."
        else:
            risk_level = "Low"
            message = f"Low likelihood of {nutrient} deficiency based on current assessment."
        
        recommendations[nutrient] = {
            "risk_level": risk_level,
            "probability": prob,
            "message": message,
            "suggested_foods": _get_nutrient_foods(nutrient),
        }
    
    return recommendations


def _get_nutrient_foods(nutrient: str) -> List[str]:
    """Return food suggestions for specific nutrients."""
    foods = {
        "Iron": [
            "Red meat (beef, lamb)",
            "Poultry (chicken, turkey)",
            "Fish and seafood",
            "Beans and lentils",
            "Spinach and dark leafy greens",
            "Fortified cereals",
            "Tofu and tempeh",
            "Quinoa"
        ],
        "Zinc": [
            "Oysters and shellfish",
            "Red meat",
            "Poultry",
            "Beans and legumes",
            "Nuts and seeds",
            "Dairy products",
            "Whole grains",
            "Dark chocolate"
        ]
    }
    return foods.get(nutrient, [])


@app.get("/nutrients")
async def get_supported_nutrients():
    """Return list of nutrients supported by the analysis system."""
    return {
        "nutrients": ["Iron", "Zinc"],
        "version": "beta",
        "description": "Beta version supports Iron and Zinc deficiency analysis"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)