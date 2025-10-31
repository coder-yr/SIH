



import os
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId

# NLP Service
from app.services.nlp_service import NLPService
from app.core.config import settings

router = APIRouter()

# Optional ML model inference integration
# Resolve candidate model directories robustly across different CWDs
def _compute_candidate_model_dirs() -> list[str]:
    candidates: list[str] = []
    # 1) Explicit env var
    env_dir = os.environ.get("RISK_MODELS_DIR")
    if env_dir:
        candidates.append(env_dir)

    # 2) Repo-root relative fallback: ai_models_backup/risk_models then ai_models/risk_models
    # risk_prediction.py is at backend/app/api/v1/endpoints/ -> go up 5 levels to repo root
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
    candidates.append(os.path.join(repo_root, "ai_models_backup", "risk_models"))
    candidates.append(os.path.join(repo_root, "ai_models", "risk_models"))

    # 3) CWD-relative legacy default (in case server started in backend/)
    candidates.append(os.path.abspath(os.path.join(os.getcwd(), "ai_models", "risk_models")))

    # Deduplicate while preserving order
    seen = set()
    unique_candidates: list[str] = []
    for c in candidates:
        if c and c not in seen:
            unique_candidates.append(c)
            seen.add(c)
    return unique_candidates

_risk_model = None

def get_risk_model():
    global _risk_model
    if _risk_model is not None:
        return _risk_model
    try:
        # Import lazily to avoid hard dependency
        from ml.inference.risk_inference import RiskModel  # type: ignore
        # Try each candidate directory until one works
        model_loaded = False
        for cand in _compute_candidate_model_dirs():
            if os.path.isdir(cand):
                try:
                    _risk_model = RiskModel(cand)
                    model_loaded = True
                    break
                except Exception:
                    # Try next candidate
                    continue
        if not model_loaded:
            _risk_model = None
    except Exception:
        _risk_model = None
    return _risk_model

class RiskFactor(BaseModel):
    category: str
    weight: float = Field(..., ge=0, le=1)
    score: float = Field(..., ge=0, le=1)
    description: str

class RiskInput(BaseModel):
    document_id: str
    text: Optional[str] = Field(None, description="Document text content for NLP analysis")
    content: Optional[str] = Field(None, description="Alias for 'text' to support frontend payloads")
    data: Optional[Dict[str, float]] = Field(
        None,
        description="Key risk factors with their scores (0-1)",
        example={
            "cost_overrun": 0.8,
            "technical_complexity": 0.6,
            "environmental_impact": 0.4,
            "resource_availability": 0.7,
            "regulatory_compliance": 0.9
        }
    )

class RiskResponse(BaseModel):
    document_id: Optional[str] = None
    risk_score: float = Field(..., ge=0, le=1)
    risk_factors: List[RiskFactor]
    risk_level: str
    recommendations: List[str]
    nlp_insights: Optional[Dict[str, Any]] = None
    analysis_date: Optional[str] = None


# Create NLP service dependency
def get_nlp_service():
    return NLPService()

# Simple deterministic text normalization to reduce variability between runs
def _normalize_text(text: Optional[str]) -> Optional[str]:
    if not text:
        return text
    try:
        # Normalize newlines and whitespace
        t = text.replace("\r\n", "\n").replace("\r", "\n")
        # Replace non-breaking spaces and tabs with single spaces
        t = t.replace("\u00A0", " ").replace("\t", " ")
        # Collapse multiple spaces/newlines
        t = "\n".join(" ".join(line.split()) for line in t.split("\n"))
        return t.strip()
    except Exception:
        return text

# ML status endpoint
@router.get("/ml/status")
async def get_ml_status():
    risk_model = get_risk_model()
    if risk_model is not None:
        return {"status": "available", "model": str(risk_model)}
    else:
        return {"status": "unavailable"}

# Helper to access MongoDB used by upload/compliance endpoints
_db_client: Optional[AsyncIOMotorClient] = None

def _get_db():
    global _db_client
    if _db_client is None:
        _db_client = AsyncIOMotorClient(settings.MONGODB_URL)
    # Use settings.MONGODB_DB (e.g., "dpr_documents") for consistency with upload/compliance
    return _db_client[settings.MONGODB_DB]

@router.get("/{document_id}", response_model=RiskResponse)
async def get_risk_for_document(
    document_id: str,
    refresh: bool = False,
    nlp_service: NLPService = Depends(get_nlp_service),
):
    """Compute risk for a stored document by ID using its extracted text.

    This aligns with the frontend's GET /risk/{document_id} call.
    """
    # Validate ObjectId format
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document ID format")

    # If not refreshing, return cached assessment when available for determinism
    db = _get_db()
    if not refresh:
        try:
            cached = await db["risk_assessments"].find_one({"document_id": document_id})
            if cached and isinstance(cached.get("result"), dict):
                # Return previously computed result
                return cached["result"]
        except Exception:
            pass

    # Load document and extract text (support multiple possible collections)
    document = None
    for coll_name in ["dpr_documents", "documents"]:
        try:
            document = await db[coll_name].find_one({"_id": ObjectId(document_id)})
            if document:
                break
        except Exception:
            continue
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    extracted = document.get("extracted_info", {}) or {}
    # try common fields where text may reside
    text_value = (
        extracted.get("text")
        or document.get("text")
        or document.get("parsed_text")
        or document.get("content")
        or None
    )
    # Fallback: try to reconstruct from pages if present
    if not text_value:
        try:
            pages = extracted.get("pages") or []
            if isinstance(pages, list) and pages:
                text_value = "\n".join([p.get("text", "") for p in pages if isinstance(p, dict)]) or None
        except Exception:
            text_value = None

    # Normalize text and delegate to the existing calculation logic
    norm_text = _normalize_text(text_value)
    risk_input = RiskInput(document_id=document_id, text=norm_text)
    result: RiskResponse = await calculate_risk(risk_input, nlp_service=nlp_service)

    # Cache result for consistent replays (idempotent reads)
    try:
        payload = result.model_dump() if hasattr(result, "model_dump") else result.dict()
        await db["risk_assessments"].update_one(
            {"document_id": document_id},
            {"$set": {"document_id": document_id, "result": payload, "updated_at": datetime.utcnow()}},
            upsert=True,
        )
    except Exception:
        pass

    return result

@router.post("", response_model=RiskResponse)
@router.post("/", response_model=RiskResponse)
async def calculate_risk(input: RiskInput, nlp_service: NLPService = Depends(get_nlp_service)):
    # Risk factor weights
    WEIGHTS = {
        "cost_overrun": 0.25,
        "technical_complexity": 0.20,
        "environmental_impact": 0.20,
        "resource_availability": 0.15,
        "regulatory_compliance": 0.20
    }
    
    # Initialize risk factors list
    risk_factors = []
    
    # NLP insights dictionary (frontend expects this, even if minimal)
    nlp_insights: Dict[str, Any] = {}
    
    # Prefer text, fall back to content, then normalize deterministically
    text_value = _normalize_text(input.text or input.content)

    # If text is provided, analyze with NLP
    if text_value:
        try:
            # Analyze document text
            doc_analysis = await nlp_service.analyze_document(text_value)
            
            # Get risk assessment
            risk_assessment = nlp_service.assess_risk_factors(text_value)
            
            # Use NLP results to modify risk scores
            data = input.data or {}
            
            # Update risk factors based on NLP analysis
            if risk_assessment["score"] > 0:
                data["risk_assessment"] = risk_assessment["score"]
                
            # Store NLP insights
            nlp_insights.update({
                "identified_risks": risk_assessment["identified_risks"],
                "missing_assessments": risk_assessment["missing_assessments"],
                "has_mitigation": risk_assessment["has_mitigation"],
                "risk_mentions": doc_analysis["risk_mentions"][:10],  # Top 10 risk mentions
                "keywords": doc_analysis["keywords"][:5]  # Top 5 keywords
            })
            
            # Build dynamic factor map from assessment
            dynamic_factors = {
                "cost_overrun": 0.5,
                "technical_complexity": 0.5,
                "environmental_impact": 0.5,
                "resource_availability": 0.5,
                "regulatory_compliance": 0.5,
            }
            # Start from provided data if present
            if input.data:
                dynamic_factors.update({k: float(v) for k, v in input.data.items() if k in dynamic_factors and isinstance(v, (int, float))})

            # Increase factors based on identified risks
            identified = set(risk_assessment.get("identified_risks", []))
            if "Financial risks" in identified:
                dynamic_factors["cost_overrun"] = max(dynamic_factors["cost_overrun"], 0.8)
            if "Technical risks" in identified:
                dynamic_factors["technical_complexity"] = max(dynamic_factors["technical_complexity"], 0.7)
            if "Environmental risks" in identified:
                dynamic_factors["environmental_impact"] = max(dynamic_factors["environmental_impact"], 0.7)
            if "Schedule risks" in identified:
                # Use resource availability as proxy for schedule risk (higher score = higher risk)
                dynamic_factors["resource_availability"] = max(dynamic_factors["resource_availability"], 0.6)
            if "Regulatory/compliance risks" in identified:
                dynamic_factors["regulatory_compliance"] = max(dynamic_factors["regulatory_compliance"], 0.7)

            # Apply mitigation reduction if mentioned
            if risk_assessment.get("has_mitigation"):
                for k in dynamic_factors:
                    dynamic_factors[k] = max(0.0, min(1.0, dynamic_factors[k] - 0.2))

            # Optional: enhance with ML model predictions if available
            try:
                risk_model = get_risk_model()
                if risk_model is not None and text_value:
                    pred = risk_model.predict(text_value)
                    probs = pred.get("probs", {})
                    # Map ML probabilities to our factor space (schedule -> resource_availability proxy)
                    mapping = {
                        "financial": "cost_overrun",
                        "environmental": "environmental_impact",
                        "regulatory": "regulatory_compliance",
                        "schedule": "resource_availability",
                    }
                    for lbl, factor_key in mapping.items():
                        p = probs.get(lbl)
                        if isinstance(p, (int, float)):
                            dynamic_factors[factor_key] = max(dynamic_factors.get(factor_key, 0.0), float(p))
                    # Mitigation probability reduces factors if strong
                    mit_p = pred.get("mitigation_prob")
                    if isinstance(mit_p, (int, float)) and mit_p >= 0.5:
                        for k in dynamic_factors:
                            dynamic_factors[k] = max(0.0, min(1.0, dynamic_factors[k] - 0.15))
                    # Attach ML prediction summary to insights in the structure the frontend expects
                    nlp_insights["ml_model_used"] = True
                    nlp_insights["ml_predictions"] = {
                        "probs": probs,
                        "mitigation_prob": mit_p,
                        "overall_score": pred.get("overall_score"),
                    }
                else:
                    # Mark ML as unavailable for UI messaging
                    nlp_insights.setdefault("ml_model_used", False)
                    nlp_insights.setdefault("ml_error", "ML models unavailable")
            except Exception as e:
                # Ignore ML errors to keep endpoint robust, but surface a hint to the UI
                nlp_insights.setdefault("ml_model_used", False)
                nlp_insights["ml_error"] = str(e)

            # Commit back to input.data for downstream computation
            input.data = dynamic_factors
                
        except Exception as e:
            # Log error but continue with manual scores
            print(f"Error in NLP analysis: {str(e)}")
            
    # If no data after NLP, use default values
    if not input.data:
        input.data = {
            "cost_overrun": 0.5,
            "technical_complexity": 0.5,
            "environmental_impact": 0.5, 
            "resource_availability": 0.5,
            "regulatory_compliance": 0.5
        }
    weighted_scores = []
    
    # Calculate weighted risk for each factor
    for factor, weight in WEIGHTS.items():
        score = input.data.get(factor, 0.0)
        weighted_scores.append(score * weight)
        
        # Create risk factor details
        risk_factors.append(RiskFactor(
            category=factor.replace('_', ' ').title(),
            weight=weight,
            score=score,
            description=get_risk_description(factor, score)
        ))
    
    # Calculate overall risk score (weighted average)
    risk_score = sum(weighted_scores)
    
    # Determine risk level
    risk_level = get_risk_level(risk_score)
    
    # Generate recommendations based on high-risk factors
    recommendations = generate_recommendations(risk_factors)
    
    return RiskResponse(
        document_id=input.document_id,
        risk_score=risk_score,
        risk_factors=risk_factors,
        risk_level=risk_level,
        recommendations=recommendations,
        analysis_date=datetime.now().isoformat(),
        nlp_insights=nlp_insights or None,
    )

def get_risk_description(factor: str, score: float) -> str:
    if score >= 0.8:
        level = "Critical"
    elif score >= 0.6:
        level = "High"
    elif score >= 0.4:
        level = "Moderate"
    else:
        level = "Low"
    
    descriptions = {
        "cost_overrun": f"{level} risk of project cost exceeding budget",
        "technical_complexity": f"{level} technical implementation challenges",
        "environmental_impact": f"{level} environmental concerns",
        "resource_availability": f"{level} resource allocation risks",
        "regulatory_compliance": f"{level} regulatory compliance issues"
    }
    return descriptions.get(factor, f"{level} risk level")

def get_risk_level(score: float) -> str:
    if score >= 0.8:
        return "Critical Risk"
    elif score >= 0.6:
        return "High Risk"
    elif score >= 0.4:
        return "Moderate Risk"
    else:
        return "Low Risk"

def generate_recommendations(risk_factors: List[RiskFactor]) -> List[str]:
    recommendations = []
    for factor in risk_factors:
        if factor.score >= 0.6:
            if factor.category == "Cost Overrun":
                recommendations.append("Review and optimize budget allocation")
                recommendations.append("Implement strict cost monitoring measures")
            elif factor.category == "Technical Complexity":
                recommendations.append("Consider breaking down complex components")
                recommendations.append("Ensure adequate technical expertise availability")
            elif factor.category == "Environmental Impact":
                recommendations.append("Conduct detailed environmental impact assessment")
                recommendations.append("Plan for environmental mitigation measures")
            elif factor.category == "Resource Availability":
                recommendations.append("Develop detailed resource allocation plan")
                recommendations.append("Consider alternative resource options")
            elif factor.category == "Regulatory Compliance":
                recommendations.append("Review all regulatory requirements")
                recommendations.append("Maintain documentation for compliance")
    
    return recommendations if recommendations else ["No high-risk factors identified"]
