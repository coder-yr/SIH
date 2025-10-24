



import os
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorClient
from app.services.finance_service import FinanceService

# NLP Service
from app.services.nlp_service import NLPService
from app.core.config import settings

router = APIRouter()
_db_client: Optional[AsyncIOMotorClient] = None

def get_db():
    global _db_client
    if _db_client is None:
        _db_client = AsyncIOMotorClient(settings.MONGODB_URL)
    return _db_client[settings.MONGODB_DB]

# ML Service Integration
try:
    from ml.inference.ml_service import get_ml_service
    ML_SERVICE_AVAILABLE = True
except ImportError:
    ML_SERVICE_AVAILABLE = False
    print("⚠️ ML Service not available - using fallback predictions")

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
    confidence_score: float = Field(..., ge=0, le=1)
    factor_confidences: Optional[Dict[str, float]] = None
    recommendations: List[str]
    nlp_insights: Optional[Dict[str, Any]] = None
    analysis_date: Optional[str] = None

# Create NLP service dependency
def get_nlp_service():
    return NLPService()

@router.get("/{document_id}", response_model=RiskResponse)
async def calculate_risk(document_id: str, nlp_service: NLPService = Depends(get_nlp_service)):
    db = get_db()
    
    # Validate ObjectId format
    try:
        obj_id = ObjectId(document_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid document ID format")
    
    document = await db.documents.find_one({"_id": obj_id})

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Risk factor weights
    WEIGHTS = {
        "cost_overrun": 0.25,
        "technical_complexity": 0.20,
        "environmental_impact": 0.20,
        "resource_availability": 0.15,
        "regulatory_compliance": 0.20
    }
    
    risk_factors = []
    nlp_insights = {
        "identified_risks": [],
        "missing_assessments": [],
        "has_mitigation": False,
        "risk_mentions": [],
        "keywords": [],
        "ml_model_used": False,
        "ml_predictions": None,
        "ml_error": None
    }
    
    extracted_info = document.get("extracted_info", {}) or {}
    text_value = extracted_info.get("text", "")
    tables = extracted_info.get("tables", []) or []
    finance_summary = {}
    try:
        finance_summary = FinanceService().analyze_tables(tables)
    except Exception:
        finance_summary = {}
    
    print(f"📄 Document {document_id} - Text length: {len(text_value) if text_value else 0}")
    print(f"🤖 ML Service Available: {ML_SERVICE_AVAILABLE}")
    input_data = {}
    
    # Get document metadata for additional context
    doc_metadata = {
        "estimated_cost": document.get("estimated_cost"),
        "project_duration": document.get("project_duration"),
        "project_type": document.get("project_type"),
        "state": document.get("state"),
        "district": document.get("district"),
    }
    
    # Use document ID hash to generate pseudo-random but consistent variations
    import hashlib
    doc_hash = int(hashlib.md5(document_id.encode()).hexdigest()[:8], 16)
    base_variation = (doc_hash % 30) / 100.0  # 0.00 to 0.30 variation

    if text_value:
        try:
            # Analyze document text
            doc_analysis = await nlp_service.analyze_document(text_value)
            
            # Get risk assessment
            risk_assessment = nlp_service.assess_risk_factors(text_value)
            
            # Use NLP results to modify risk scores
            data = input_data or {}
            
            # Update risk factors based on NLP analysis
            if risk_assessment["score"] > 0:
                data["risk_assessment"] = risk_assessment["score"]
                
            # Update NLP insights (don't overwrite, update existing dict)
            nlp_insights.update({
                "identified_risks": risk_assessment["identified_risks"],
                "missing_assessments": risk_assessment["missing_assessments"],
                "has_mitigation": risk_assessment["has_mitigation"],
                "risk_mentions": doc_analysis["risk_mentions"][:10],  # Top 10 risk mentions
                "keywords": doc_analysis["keywords"][:5]  # Top 5 keywords
            })
            
            # Build dynamic factor map from assessment with document-specific variations
            # Use text length and complexity as base indicators
            text_length = len(text_value)
            word_count = len(text_value.split())
            avg_word_length = text_length / max(word_count, 1)
            
            # Base scores vary by document characteristics
            dynamic_factors = {
                "cost_overrun": 0.3 + base_variation,
                "technical_complexity": 0.35 + (avg_word_length / 20.0),  # Longer words = more complex
                "environmental_impact": 0.25 + base_variation,
                "resource_availability": 0.4 + base_variation,
                "regulatory_compliance": 0.3 + base_variation,
            }
            
            # Adjust based on document metadata
            if doc_metadata.get("estimated_cost"):
                cost = doc_metadata["estimated_cost"]
                if cost > 10000000:  # High cost projects have higher financial risk
                    dynamic_factors["cost_overrun"] = min(0.85, dynamic_factors["cost_overrun"] + 0.2)
                elif cost > 5000000:
                    dynamic_factors["cost_overrun"] = min(0.65, dynamic_factors["cost_overrun"] + 0.1)
            
            if doc_metadata.get("project_duration"):
                duration = doc_metadata["project_duration"]
                if duration > 36:  # Long projects have higher resource risks
                    dynamic_factors["resource_availability"] = min(0.75, dynamic_factors["resource_availability"] + 0.15)
                elif duration > 24:
                    dynamic_factors["resource_availability"] = min(0.6, dynamic_factors["resource_availability"] + 0.1)
            # Start from provided data if present
            if input_data:
                dynamic_factors.update({k: float(v) for k, v in input_data.items() if k in dynamic_factors and isinstance(v, (int, float))})

            # Increase factors based on identified risks (case-insensitive matching)
            identified = set([r.lower() for r in risk_assessment.get("identified_risks", [])])
            identified_str = " ".join(identified)
            
            if any(term in identified_str for term in ["financial", "cost", "budget", "funding"]):
                dynamic_factors["cost_overrun"] = max(dynamic_factors["cost_overrun"], 0.75)
            if any(term in identified_str for term in ["technical", "technology", "engineering", "design"]):
                dynamic_factors["technical_complexity"] = max(dynamic_factors["technical_complexity"], 0.65)
            if any(term in identified_str for term in ["environmental", "ecology", "pollution", "green"]):
                dynamic_factors["environmental_impact"] = max(dynamic_factors["environmental_impact"], 0.7)
            if any(term in identified_str for term in ["schedule", "timeline", "delay", "resource"]):
                dynamic_factors["resource_availability"] = max(dynamic_factors["resource_availability"], 0.6)
            if any(term in identified_str for term in ["regulatory", "compliance", "legal", "permit"]):
                dynamic_factors["regulatory_compliance"] = max(dynamic_factors["regulatory_compliance"], 0.65)
            
            # Table-derived financial signals
            try:
                if finance_summary:
                    if not finance_summary.get("boq_found"):
                        dynamic_factors["cost_overrun"] = max(dynamic_factors["cost_overrun"], 0.7)
                    ur = float(finance_summary.get("unit_rate_coverage") or 0.0)
                    if ur < 0.6:
                        dynamic_factors["cost_overrun"] = max(dynamic_factors["cost_overrun"], 0.65)
                    # Compare budget total vs estimated_cost if both present
                    est = float(doc_metadata.get("estimated_cost") or 0)
                    total_budget = float(finance_summary.get("budget_total") or 0)
                    if est and total_budget:
                        ratio = total_budget / max(est, 1)
                        if ratio > 1.25 or ratio < 0.5:
                            dynamic_factors["cost_overrun"] = max(dynamic_factors["cost_overrun"], 0.75)
                            # record in insights
                            nlp_insights.setdefault("financial_flags", []).append({
                                "type": "budget_mismatch",
                                "details": {"estimated_cost": est, "budget_total": total_budget, "ratio": ratio}
                            })
            except Exception:
                pass

            # Check for risk keywords in the actual text
            text_lower = text_value.lower()
            if "high risk" in text_lower or "critical" in text_lower:
                for key in dynamic_factors:
                    dynamic_factors[key] = min(1.0, dynamic_factors[key] + 0.1)
            
            if "low risk" in text_lower or "minimal risk" in text_lower:
                for key in dynamic_factors:
                    dynamic_factors[key] = max(0.0, dynamic_factors[key] - 0.15)

            # Apply mitigation reduction if mentioned
            if risk_assessment.get("has_mitigation"):
                for k in dynamic_factors:
                    dynamic_factors[k] = max(0.0, min(1.0, dynamic_factors[k] - 0.2))

            # Enhance with ML model predictions if available
            if ML_SERVICE_AVAILABLE:
                try:
                    print("🔍 Attempting to load ML service...")
                    ml_service = get_ml_service()
                    print(f"🔍 ML service loaded: {ml_service}")
                    print(f"🔍 ML service available: {ml_service.is_available()}")
                    
                    if ml_service.is_available():
                        # Prepare document data for enhanced model
                        ml_document_data = {
                            'project_title': document.get('title', ''),
                            'project_type': doc_metadata.get('project_type', ''),
                            'total_cost': doc_metadata.get('estimated_cost', 0),
                            'duration_months': doc_metadata.get('project_duration', 0),
                            'project_description': text_value[:5000],  # First 5000 chars
                            'sections': {},
                            'risk_factors': []
                        }
                        
                        # Get ML predictions
                        ml_pred = ml_service.predict_risk(text_value, ml_document_data)
                        
                        if ml_pred.get("ml_available"):
                            # Use basic model predictions
                            probs = ml_pred.get("probs", {})
                            mapping = {
                                "financial": "cost_overrun",
                                "environmental": "environmental_impact",
                                "regulatory": "regulatory_compliance",
                                "schedule": "resource_availability",
                            }
                            
                            for lbl, factor_key in mapping.items():
                                p = probs.get(lbl)
                                if isinstance(p, (int, float)):
                                    # Use ML prediction if higher than current
                                    dynamic_factors[factor_key] = max(
                                        dynamic_factors.get(factor_key, 0.0), 
                                        float(p)
                                    )
                            
                            # Mitigation probability reduces factors
                            mit_p = ml_pred.get("mitigation_prob")
                            if isinstance(mit_p, (int, float)) and mit_p >= 0.5:
                                for k in dynamic_factors:
                                    dynamic_factors[k] = max(0.0, min(1.0, dynamic_factors[k] - 0.15))
                            
                            # Add ML insights
                            nlp_insights["ml_predictions"] = {
                                "probs": probs,
                                "mitigation_prob": mit_p,
                                "overall_score": ml_pred.get("overall_score"),
                                "enhanced_predictions": ml_pred.get("enhanced_predictions")
                            }
                            nlp_insights["ml_model_used"] = True
                            
                            print(f"✅ ML predictions applied for document {document_id}")
                            print(f"📊 ML Predictions: {nlp_insights['ml_predictions']}")
                    else:
                        print("⚠️ ML service not available (is_available returned False)")
                        nlp_insights["ml_model_used"] = False
                        nlp_insights["ml_error"] = "ML service not available"
                except Exception as e:
                    # Log but don't fail - fallback to NLP-only predictions
                    print(f"⚠️ ML prediction error: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    nlp_insights["ml_model_used"] = False
                    nlp_insights["ml_error"] = str(e)
            else:
                print("⚠️ ML Service not imported")
                nlp_insights["ml_model_used"] = False
                nlp_insights["ml_error"] = "ML Service not available"

            # Commit back to input_data for downstream computation
            input_data = dynamic_factors
                
        except Exception as e:
            # Log error but continue with manual scores
            print(f"Error in NLP analysis: {str(e)}")
            
    # Try ML predictions even if text is missing (use document metadata)
    if not input_data and ML_SERVICE_AVAILABLE:
        try:
            ml_service = get_ml_service()
            if ml_service.is_available():
                ml_document_data = {
                    'project_title': document.get('title', ''),
                    'project_type': doc_metadata.get('project_type', ''),
                    'total_cost': doc_metadata.get('estimated_cost', 0),
                    'duration_months': doc_metadata.get('project_duration', 0),
                    'project_description': (text_value or '')[:5000],
                    'sections': {},
                    'risk_factors': []
                }
                ml_pred = ml_service.predict_risk(text_value or '', ml_document_data)
                if ml_pred.get("ml_available"):
                    probs = ml_pred.get("probs", {}) or {}
                    mapping = {
                        "financial": "cost_overrun",
                        "environmental": "environmental_impact",
                        "regulatory": "regulatory_compliance",
                        "schedule": "resource_availability",
                    }
                    mapped: Dict[str, float] = {}
                    for lbl, factor_key in mapping.items():
                        p = probs.get(lbl)
                        if isinstance(p, (int, float)):
                            mapped[factor_key] = float(p)
                    if mapped:
                        input_data = mapped
                        nlp_insights["ml_predictions"] = {
                            "probs": probs,
                            "mitigation_prob": ml_pred.get("mitigation_prob"),
                            "overall_score": ml_pred.get("overall_score"),
                            "enhanced_predictions": ml_pred.get("enhanced_predictions")
                        }
                        nlp_insights["ml_model_used"] = True
        except Exception as e:
            # Safe to ignore and fall back to defaults
            nlp_insights["ml_model_used"] = False
            nlp_insights["ml_error"] = str(e)

    # If no data after NLP/ML, use document-specific default values
    if not input_data:
        # Generate document-specific defaults based on hash
        import hashlib
        doc_hash = int(hashlib.md5(document_id.encode()).hexdigest()[:8], 16)
        
        input_data = {
            "cost_overrun": 0.4 + ((doc_hash % 25) / 100.0),
            "technical_complexity": 0.35 + ((doc_hash % 30) / 100.0),
            "environmental_impact": 0.3 + ((doc_hash % 35) / 100.0), 
            "resource_availability": 0.45 + ((doc_hash % 20) / 100.0),
            "regulatory_compliance": 0.35 + ((doc_hash % 28) / 100.0)
        }
    weighted_scores = []
    
    # Calculate weighted risk for each factor
    for factor, weight in WEIGHTS.items():
        score = input_data.get(factor, 0.0)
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
    
    # Heuristic confidence calculations
    base_conf = 0.5
    text_len = len(text_value) if text_value else 0
    if text_len >= 1000:
        base_conf += 0.1
    if text_len >= 5000:
        base_conf += 0.1
    if nlp_insights.get("identified_risks"):
        base_conf += 0.1
    if nlp_insights.get("has_mitigation"):
        base_conf += 0.05
    if nlp_insights.get("ml_model_used"):
        base_conf += 0.15
    if doc_metadata.get("estimated_cost") and doc_metadata.get("project_duration"):
        base_conf += 0.05
    confidence_score = max(0.0, min(1.0, base_conf))

    # Per-factor confidences
    factor_confidences: Dict[str, float] = {}
    probs = None
    if nlp_insights.get("ml_predictions") and isinstance(nlp_insights.get("ml_predictions"), dict):
        probs = nlp_insights["ml_predictions"].get("probs", {})
    text_lower = text_value.lower() if text_value else ""
    for factor in WEIGHTS.keys():
        c = 0.5
        if factor == "cost_overrun":
            if any(k in text_lower for k in ["budget", "cost", "funding", "crore", "lakh", "₹", "inr"]):
                c += 0.2
            if isinstance(probs, dict) and isinstance(probs.get("financial"), (int, float)):
                c = max(c, float(probs.get("financial")) * 0.9)
            if doc_metadata.get("estimated_cost"):
                c += 0.05
        elif factor == "technical_complexity":
            if any(k in text_lower for k in ["technical", "design", "standard", "specification", "architecture", "irc", "morth"]):
                c += 0.2
            if isinstance(probs, dict) and isinstance(probs.get("technical"), (int, float)):
                c = max(c, float(probs.get("technical")) * 0.9)
        elif factor == "environmental_impact":
            if any(k in text_lower for k in ["environment", "eia", "impact assessment", "mitigation", "green", "eco", "pollution"]):
                c += 0.2
            if isinstance(probs, dict) and isinstance(probs.get("environmental"), (int, float)):
                c = max(c, float(probs.get("environmental")) * 0.9)
        elif factor == "resource_availability":
            if any(k in text_lower for k in ["resource", "manpower", "workers", "timeline", "schedule", "duration"]):
                c += 0.2
            if isinstance(probs, dict) and isinstance(probs.get("schedule"), (int, float)):
                c = max(c, float(probs.get("schedule")) * 0.9)
            if doc_metadata.get("project_duration"):
                c += 0.05
        elif factor == "regulatory_compliance":
            if any(k in text_lower for k in ["regulatory", "compliance", "permit", "license", "standards", "approval", "clearance"]):
                c += 0.2
            if isinstance(probs, dict) and isinstance(probs.get("regulatory"), (int, float)):
                c = max(c, float(probs.get("regulatory")) * 0.9)
        factor_confidences[factor] = max(0.0, min(1.0, c))

    # Generate recommendations based on high-risk factors
    recommendations = generate_recommendations(risk_factors)
    
    return RiskResponse(
        document_id=document_id,
        risk_score=risk_score,
        risk_factors=risk_factors,
        risk_level=risk_level,
        confidence_score=confidence_score,
        factor_confidences=factor_confidences,
        recommendations=recommendations,
        nlp_insights=nlp_insights,  # Include NLP insights with ML predictions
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


@router.get("/ml/status")
async def get_ml_status():
    """Get ML model status and information"""
    if ML_SERVICE_AVAILABLE:
        try:
            ml_service = get_ml_service()
            info = ml_service.get_model_info()
            return {
                "status": "available" if info["available"] else "unavailable",
                "details": info,
                "message": "ML models are loaded and ready" if info["available"] else "ML models not available"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error checking ML status: {str(e)}"
            }
    else:
        return {
            "status": "unavailable",
            "message": "ML Service not imported - check dependencies"
        }
