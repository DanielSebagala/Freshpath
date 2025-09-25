# app/aids_anal.py
import os
import json
from typing import Dict, List, Union, Any, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# ── Optional: Beta pipeline (wrapped to avoid hard import failures) ────────────
try:
    from app.beta_runtime import score_iron_zinc as _score_iron_zinc, beta_health as _beta_health
    def score_iron_zinc(answers: Dict[str, Any], top_k: int = 2):
        return _score_iron_zinc(answers, top_k=top_k)
    def beta_health():
        return _beta_health()
except Exception:
    def score_iron_zinc(answers: Dict[str, Any], top_k: int = 2):
        return {"note": "beta_runtime not available", "answers": answers, "top_k": top_k}
    def beta_health():
        return {"status": "ok", "beta_runtime": "not_loaded"}

# ── Core utils (defensive imports to prevent startup failure) ──────────────────
try:
    from app.utils.data_cleaning import clean_answers
except Exception:
    def clean_answers(d: Dict[str, Any]) -> Dict[str, Any]:
        # Safe fallback: pass-through
        return d

# Context builder (safe wrapper)
CONTEXT_ERROR: Optional[str] = None
CONTEXT: Dict[str, Any] = {}
try:
    from app.utils.context import build_context
except Exception as e:
    CONTEXT_ERROR = f"Failed to import build_context: {e}"
    build_context = None  # type: ignore

# Scoring (defensive import)
try:
    from app.utils.scoring import compute_scores, normalize_scores
except Exception as e:
    compute_scores = None  # type: ignore
    normalize_scores = None  # type: ignore
    if CONTEXT_ERROR:
        CONTEXT_ERROR += f" | scoring import error: {e}"
    else:
        CONTEXT_ERROR = f"scoring import error: {e}"

# ── Build shared scoring context (won’t crash if files missing) ────────────────
APP_ROOT = os.path.dirname(os.path.abspath(__file__))  # .../app
CONTEXT = {}
if not CONTEXT_ERROR and build_context is not None:
    try:
        # Load ALL deficiencies from the backend file (fallback to Iron/Zinc)
        db_path = os.path.join(APP_ROOT, "freshpath_deficiency_backend.json")
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                rows = json.load(f)
            _ALL_NUTRIENTS = sorted(
                { (r.get("Deficiency") or r.get("name")) for r in rows if (r.get("Deficiency") or r.get("name")) }
            )
        except Exception:
            _ALL_NUTRIENTS = ["Iron", "Zinc"]  # safe fallback

        CONTEXT = build_context(app_root=APP_ROOT, nutrients=_ALL_NUTRIENTS)
    except Exception as e:
        CONTEXT_ERROR = f"build_context failed: {e}"
        CONTEXT = {}
else:
    CONTEXT = {}

# ── Optional: Supabase (do not hard-crash if not installed) ───────────────────
try:
    from supabase import create_client, Client  # type: ignore
    SUPABASE_URL = os.getenv("SUPABASE_URL", "https://vkphcufmsrwkoxwsiduu.supabase.co")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZrcGhjdWZtc3J3a294d3NpZHV1Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NDkxNTMzNjEsImV4cCI6MjA2NDcyOTM2MX0.KLev6DHR-zDqcRAFXmJu-NXORRDfOgJv1YvEJfZL958")
    supabase: Optional["Client"] = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception:
    supabase = None

# ── FastAPI setup ──────────────────────────────────────────────────────────────
app = FastAPI(title="FreshPath Backend (Iron/Zinc Beta)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Models ────────────────────────────────────────────────────────────────────
from pydantic import BaseModel
class SurveyPayload(BaseModel):
    answers: Dict[str, Any]

class BetaScoreRequest(BaseModel):
    answers: Dict[str, Union[str, List[str]]]

# ── Utility: assert context/scorer availability inside endpoints ───────────────
def _require_context():
    if CONTEXT_ERROR:
        raise HTTPException(status_code=500, detail=f"Context not available: {CONTEXT_ERROR}")
    if not CONTEXT:
        raise HTTPException(status_code=500, detail="Context is empty.")

def _require_scoring():
    if compute_scores is None or normalize_scores is None:
        raise HTTPException(status_code=500, detail="Scoring functions not available.")

# ── Beta endpoints ────────────────────────────────────────────────────────────
@app.get("/beta/health")
def beta_healthcheck():
    return beta_health()

@app.post("/beta/score")
def beta_score(req: BetaScoreRequest):
    return {"results": score_iron_zinc(req.answers, top_k=2)}

# ── Debug endpoints ───────────────────────────────────────────────────────────
@app.get("/debug-context")
def debug_context():
    if CONTEXT_ERROR:
        return {"ok": False, "error": CONTEXT_ERROR}

    lr_maps_summary = {}
    try:
        lr_maps = CONTEXT.get("lr_maps", {})
        lr_maps_summary = {k: (len(v) if isinstance(v, dict) else 0) for k, v in lr_maps.items()}
    except Exception:
        lr_maps_summary = {}

    case_mats_summary = {}
    try:
        case_mats = CONTEXT.get("case_mats", {})
        case_mats_summary = {
            k: (int(v.shape[0]) if hasattr(v, "shape") else 0)
            for k, v in case_mats.items()
        }
    except Exception:
        case_mats_summary = {}

    return {
        "ok": True,
        "idf_size": len(CONTEXT.get("idf_map", {})),
        "suppression_size": len(CONTEXT.get("suppression_index", {})),
        "lr_maps": lr_maps_summary,
        "case_mats": case_mats_summary,
        "deficiencies": [d.get("Deficiency") or d.get("name") for d in CONTEXT.get("deficiencies", [])],
    }

# ── Quick test endpoint (your iron-heavy scenario) ────────────────────────────
@app.get("/test-analyze")
def test_analyze():
    _require_context()
    _require_scoring()

    fake: Dict[str, Any] ={
  "diet_type": "vegetarian_diet",
  "phytate_rich_diet": "daily",
  "red_meat_frequency": "never",
  "oyster_consumption": "never",
  "celiac_or_ibd": "yes",
  "chronic_diarrhea": "yes",
  "bariatric_surgery": "no",
  "pregnancy_status": "none",
  "lactation": "no",
  "alcohol_use": "heavy",
  "ppi_use": "no",
  "tea_with_meals": "never",
  "blood_donation_12mo": "no",
  "menses_flow": "none",
  "menses_duration_days": 0,
  "postpartum_12mo": "no",
  "biological_sex": "male",
  "supplement_use": [],
  "physical_or_emotional_discomforts": ["hair_loss", "poor_wound_healing", "skin_rash_dermatitis", "loss_of_taste_or_smell"]
}



    cleaned = clean_answers(fake)
    raw = compute_scores(
        user_answers=cleaned,
        deficiencies=CONTEXT["deficiencies"],
        idf_map=CONTEXT["idf_map"],
        specificity_factors=CONTEXT.get("specificity_factors", {}),
        suppression_index=CONTEXT.get("suppression_index", {}),
         ctx=CONTEXT,   # <— add this
    )
    normalized = normalize_scores(raw)

    return {"cleaned": cleaned, "raw": raw, "normalized": normalized}

# ── Evaluation helpers ────────────────────────────────────────────────────────
@app.get("/evaluate-iron")
def evaluate_iron():
    _require_context()
    try:
        from app.utils.scoring import evaluate_iron_cases
        return evaluate_iron_cases()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"evaluate_iron failed: {e}")

@app.get("/evaluate-zinc")
def evaluate_zinc():
    _require_context()
    try:
        from app.utils.scoring import evaluate_zinc_cases
        return evaluate_zinc_cases()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"evaluate_zinc failed: {e}")

# ── Production-ish scoring endpoint ───────────────────────────────────────────
from app.utils.scoring import compute_scores, normalize_scores
from app.utils.context import build_context

# … build CONTEXT at import time (as we discussed earlier) …

@app.post("/analyze")
def analyze(payload: Dict[str, Any]):
    answers = (payload or {}).get("answers", {}) or {}

    # Pull pieces from the prebuilt CONTEXT
    deficiencies         = CONTEXT.get("deficiencies", [])
    idf_map              = CONTEXT.get("idf_map", {}) or CONTEXT.get("idf", {})
    specificity_factors  = CONTEXT.get("specificity_factors", {})
    suppression_index    = CONTEXT.get("suppression_index", {})

    raw = compute_scores(
        answers,
        deficiencies,
        idf_map=idf_map,
        specificity_factors=specificity_factors,
        suppression_index=suppression_index,
        ctx=CONTEXT,  # pass the full context so we have lr_maps, features, case_vectors, etc.
    )

    normalized = normalize_scores(raw)  # this should add 'likelihood' & 'risk_level'
    # (optional) sort & cap
    normalized.sort(key=lambda d: d.get("likelihood", 0.0), reverse=True)
    return {"deficiency_risk": normalized[:6]}
