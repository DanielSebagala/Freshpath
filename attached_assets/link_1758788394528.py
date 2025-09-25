from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import json
from pydantic import BaseModel
from typing import Dict
# (import previous functions: clean_answers, compute_scores, normalize_scores, etc.)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or restrict to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

with open("freshpath_deficiency_backend.json") as f:
    deficiencies = json.load(f)

class SurveyInput(BaseModel):
    answers: Dict

@app.post("/analyze")
def analyze_user(answers: SurveyInput):
    user_answers = clean_answers(answers.answers)
    raw_scores = compute_scores(user_answers, deficiencies)
    top_deficiencies = normalize_scores(raw_scores)

    result = {
        "deficiency_risk": [
            {
                "name": d["name"],
                "likelihood": d["likelihood"],
                "matched_risks": d["matched_risks"],
                "suggested_foods": d["suggested_foods"]
            }
            for d in top_deficiencies
        ]
    }
    return result
