



import os
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

# NLP Service
from app.services.nlp_service import NLPService

router = APIRouter()

# Optional ML model inference integration
RISK_MODELS_DIR = os.environ.get(
    "RISK_MODELS_DIR",
    os.path.abspath(os.path.join(os.getcwd(), "ai_models", "risk_models"))
)
_risk_model = None

def get_risk_model():
    global _risk_model
    if _risk_model is not None:
        return _risk_model
    try:
        # Import lazily to avoid hard dependency
        from ml.inference.risk_inference import RiskModel  # type: ignore
        if os.path.isdir(RISK_MODELS_DIR):
            _risk_model = RiskModel(RISK_MODELS_DIR)
        else:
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
    
    # NLP insights dictionary
    nlp_insights = None
    
    # Prefer text, fall back to content
    text_value = input.text or input.content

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
            nlp_insights = {
                "identified_risks": risk_assessment["identified_risks"],
                "missing_assessments": risk_assessment["missing_assessments"],
                "has_mitigation": risk_assessment["has_mitigation"],
                "risk_mentions": doc_analysis["risk_mentions"][:10],  # Top 10 risk mentions
                "keywords": doc_analysis["keywords"][:5]  # Top 5 keywords
            }
            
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
                if risk_model is not None:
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
                    # Optionally, attach ML prediction summary to insights
                    if nlp_insights is not None:
                        nlp_insights["ml_probs"] = probs
                        nlp_insights["ml_mitigation_prob"] = mit_p
                        nlp_insights["ml_overall_score"] = pred.get("overall_score")
            except Exception as _:
                # Ignore ML errors to keep endpoint robust
                pass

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
        analysis_date=datetime.now().isoformat()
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
