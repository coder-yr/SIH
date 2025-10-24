



from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from app.core.config import settings
from app.services.finance_service import FinanceService

# NLP Service
from app.services.nlp_service import NLPService

router = APIRouter()
_db_client: Optional[AsyncIOMotorClient] = None

def get_db():
    global _db_client
    if _db_client is None:
        _db_client = AsyncIOMotorClient(settings.MONGODB_URL)
    return _db_client[settings.MONGODB_DB]

class ComplianceCategory(str, Enum):
    SAFETY = "safety"
    ENVIRONMENTAL = "environmental"
    FINANCIAL = "financial"
    TECHNICAL = "technical"
    REGULATORY = "regulatory"

class ComplianceIssue(BaseModel):
    category: ComplianceCategory
    severity: str = Field(..., pattern="^(critical|high|medium|low)$")
    description: str
    recommendation: str

class ComplianceInput(BaseModel):
    document_id: str
    text: Optional[str] = Field(None, description="Document text content for NLP analysis")
    content: Optional[str] = Field(None, description="Alias for 'text' to support frontend payloads")
    data: Optional[Dict[str, Dict[str, bool]]] = Field(
        None,
        description="Compliance checklist status by category",
        example={
            "safety": {
                "risk_assessment": True,
                "safety_protocols": False
            },
            "environmental": {
                "impact_study": True,
                "mitigation_plan": True
            }
        }
    )

class ComplianceResponse(BaseModel):
    document_id: Optional[str] = None
    compliance_score: float = Field(..., ge=0, le=100)
    overall_status: str
    issues: List[ComplianceIssue]
    category_scores: Dict[str, float]
    recommendations: List[str]
    nlp_insights: Optional[Dict[str, Any]] = None
    analysis_date: Optional[str] = None
    audit: Optional[Dict[str, Any]] = None

# Create NLP service dependency
def get_nlp_service():
    return NLPService()

# Support both with and without trailing slash to avoid redirect (which can lose CORS headers)
@router.post("", response_model=ComplianceResponse)
@router.post("/", response_model=ComplianceResponse)
async def check_compliance(input: ComplianceInput, nlp_service: NLPService = Depends(get_nlp_service)):
    # NLP insights dictionary
    nlp_insights = None
    text_value = input.text or input.content or None

    # Load document for extracted_info and metadata
    document = None
    extracted_info: Dict[str, Any] = {}
    pages: List[Dict[str, Any]] = []
    tables: List[Dict[str, Any]] = []
    finance_summary: Dict[str, Any] = {}
    try:
        db = get_db()
        obj_id = ObjectId(input.document_id)
        document = await db.documents.find_one({"_id": obj_id})
        if document:
            extracted_info = document.get("extracted_info", {}) or {}
            pages = extracted_info.get("pages", []) or []
            tables = extracted_info.get("tables", []) or []
            if not text_value:
                text_value = extracted_info.get("text") or None
            # Analyze finance tables
            finance_summary = FinanceService().analyze_tables(tables)
    except Exception:
        document = None
    
    # Ensure input.data is a dictionary to prevent AttributeError when accessing .get
    # This also makes the endpoint resilient to empty or minimal payloads
    if input.data is None:
        input.data = {}
    
    # Process document text with NLP if provided
    if text_value:
        try:
            # Analyze document text
            doc_analysis = await nlp_service.analyze_document(text_value)
            
            # Extract missing sections
            missing_sections = nlp_service.extract_missing_sections(text_value)
            
            # Get identified sections
            identified_sections = list(doc_analysis["sections"].keys())
            
            # Generate compliance data based on NLP analysis
            if not input.data:
                input.data = {}
                
                # Check for safety compliance based on text
                input.data["safety"] = {
                    "risk_assessment": "risk assessment" in text_value.lower(),
                    "safety_protocols": "safety protocol" in text_value.lower(),
                    "emergency_procedures": "emergency procedure" in text_value.lower(),
                    "safety_training": "safety training" in text_value.lower()
                }
                
                # Check for environmental compliance based on text
                input.data["environmental"] = {
                    "impact_study": "impact study" in text_value.lower() or "environmental impact" in text_value.lower(),
                    "mitigation_plan": "mitigation plan" in text_value.lower(),
                    "waste_management": "waste management" in text_value.lower(),
                    "eco_friendly_measures": "eco friendly" in text_value.lower() or "sustainable" in text_value.lower()
                }
                
                text_lower = text_value.lower()
                input.data["financial"] = {
                    "budget_breakdown": ("budget" in text_lower) or ("boq" in text_lower) or ("bill of quantities" in text_lower) or ("cost estimate" in text_lower) or ("cost estimates" in text_lower),
                    "cost_analysis": ("cost analysis" in text_lower) or ("roi" in text_lower) or ("return on investment" in text_lower),
                    "funding_sources": ("funding" in text_lower) or ("grant" in text_lower) or ("loan" in text_lower) or ("finance" in text_lower) or ("investment" in text_lower),
                    "roi_calculation": ("roi" in text_lower) or ("return on investment" in text_lower) or ("benefit-cost" in text_lower) or ("bcr" in text_lower)
                }
                input.data["technical"] = {
                    "specifications": ("specification" in text_lower) or ("specifications" in text_lower) or ("irc" in text_lower) or ("morth" in text_lower) or ("standard" in text_lower) or ("standards" in text_lower),
                    "methodology": ("methodology" in text_lower) or ("approach" in text_lower) or ("procedure" in text_lower) or ("process" in text_lower),
                    "quality_standards": ("quality" in text_lower) or ("standard" in text_lower) or ("is:" in text_lower) or ("bis" in text_lower),
                    "testing_procedures": ("testing" in text_lower) or ("qa" in text_lower) or ("qc" in text_lower) or ("test procedure" in text_lower)
                }
                input.data["regulatory"] = {
                    "permits_licenses": ("permit" in text_lower) or ("license" in text_lower) or ("licence" in text_lower) or ("clearance" in text_lower) or ("approval" in text_lower) or ("consent" in text_lower),
                    "legal_requirements": ("legal" in text_lower) or ("act" in text_lower) or ("rules" in text_lower) or ("regulation" in text_lower) or ("law" in text_lower) or ("compliance" in text_lower),
                    "standards_compliance": ("compliance" in text_lower) or ("standard" in text_lower) or ("irc" in text_lower) or ("morth" in text_lower),
                    "documentation": ("documentation" in text_lower) or ("annexure" in text_lower) or ("appendix" in text_lower) or ("certificate" in text_lower)
                }
                
            # Store NLP insights
            nlp_insights = {
                "missing_sections": missing_sections,
                "identified_sections": identified_sections,
                "keywords": doc_analysis["keywords"][:5],
                "entities": [e for e in doc_analysis["entities"] if e["label"] in ["ORG", "LAW", "GPE"]][:10]
            }
            
        except Exception as e:
            # Log error but continue with manual data
            print(f"Error in NLP analysis: {str(e)}")
    
    # Required compliance items by category
    COMPLIANCE_REQUIREMENTS = {
        "safety": [
            "risk_assessment",
            "safety_protocols",
            "emergency_procedures",
            "safety_training"
        ],
        "environmental": [
            "impact_study",
            "mitigation_plan",
            "waste_management",
            "eco_friendly_measures"
        ],
        "financial": [
            "budget_breakdown",
            "cost_analysis",
            "funding_sources",
            "roi_calculation"
        ],
        "technical": [
            "specifications",
            "methodology",
            "quality_standards",
            "testing_procedures"
        ],
        "regulatory": [
            "permits_licenses",
            "legal_requirements",
            "standards_compliance",
            "documentation"
        ]
    }
    
    issues = []
    category_scores = {}
    total_score = 0
    categories_checked = 0
    
    # Check each category
    for category, requirements in COMPLIANCE_REQUIREMENTS.items():
        category_data = input.data.get(category, {})
        met_requirements = sum(1 for req in requirements if category_data.get(req, False))
        total_requirements = len(requirements)
        
        # Calculate category score
        if total_requirements > 0:
            category_score = (met_requirements / total_requirements) * 100
            category_scores[category] = category_score
            total_score += category_score
            categories_checked += 1
            
            # Check for issues
            if category_score < 100:
                missing_items = [req for req in requirements if not category_data.get(req, False)]
                severity = get_severity_level(category_score)
                
                issues.append(ComplianceIssue(
                    category=category,
                    severity=severity,
                    description=f"Missing {len(missing_items)} required items in {category}",
                    recommendation=get_recommendation(category, missing_items)
                ))
    
    # Apply additional rule-based checks using text/tables to refine scores and issues
    try:
        text_lower = (text_value or "").lower()
        def clamp(x: float) -> float:
            return max(0.0, min(100.0, x))

        # Environmental: penalize if talks about environmental aspects but lacks EIA/impact assessment
        if "environment" in text_lower or "environmental" in text_lower:
            if "eia" not in text_lower and "impact assessment" not in text_lower:
                prev = category_scores.get("environmental", 0.0)
                category_scores["environmental"] = clamp(prev - 10.0)
                issues.append(ComplianceIssue(
                    category="environmental",
                    severity=get_severity_level(category_scores["environmental"]),
                    description="Environmental section lacks EIA/impact assessment",
                    recommendation="Complete environmental impact assessment and include findings"
                ))

        # Regulatory: penalize if permits/clearances are missing
        if any(k in text_lower for k in ["regulatory", "compliance", "legal", "permit", "license", "licence", "clearance", "approval", "consent"]):
            if not any(k in text_lower for k in ["permit", "license", "licence", "clearance", "approval", "consent"]):
                prev = category_scores.get("regulatory", 0.0)
                category_scores["regulatory"] = clamp(prev - 10.0)
                issues.append(ComplianceIssue(
                    category="regulatory",
                    severity=get_severity_level(category_scores["regulatory"]),
                    description="Regulatory approvals/clearances not referenced",
                    recommendation="List required permits and attach clearance/approval references"
                ))

        # Technical: penalize if standards not referenced
        if any(k in text_lower for k in ["technical", "specification", "design", "standard", "irc", "morth"]):
            if not any(k in text_lower for k in ["irc", "morth", "is:", "bis", "standard"]):
                prev = category_scores.get("technical", 0.0)
                category_scores["technical"] = clamp(prev - 5.0)
                issues.append(ComplianceIssue(
                    category="technical",
                    severity=get_severity_level(category_scores["technical"]),
                    description="No reference to applicable technical standards",
                    recommendation="Cite relevant standards (e.g., IRC/MoRTH/IS) in technical sections"
                ))

        # Financial: penalize if no budget/BOQ
        if any(k in text_lower for k in ["financial", "budget", "cost"]):
            if not any(k in text_lower for k in ["budget", "boq", "bill of quantities", "cost estimate", "cost estimates"]):
                prev = category_scores.get("financial", 0.0)
                category_scores["financial"] = clamp(prev - 10.0)
                issues.append(ComplianceIssue(
                    category="financial",
                    severity=get_severity_level(category_scores["financial"]),
                    description="Missing detailed budget/BOQ",
                    recommendation="Provide budget breakdown and Bill of Quantities"
                ))

        # Use table-derived checks for BOQ and unit rates
        if finance_summary:
            if not finance_summary.get("boq_found"):
                prev = category_scores.get("financial", 0.0)
                category_scores["financial"] = clamp(prev - 10.0)
                pages_hint = []
                try:
                    pages_hint = [bt.get("page") for bt in finance_summary.get("boq_tables") or [] if bt.get("page")]
                except Exception:
                    pages_hint = []
                issues.append(ComplianceIssue(
                    category="financial",
                    severity=get_severity_level(category_scores["financial"]),
                    description=f"BOQ tables not detected{f' (pages: {pages_hint})' if pages_hint else ''}",
                    recommendation="Ensure Bill of Quantities with item, quantity, unit rate and amount is included"
                ))
            else:
                # Unit-rate coverage too low
                ur = float(finance_summary.get("unit_rate_coverage") or 0.0)
                if ur < 0.6:
                    prev = category_scores.get("financial", 0.0)
                    category_scores["financial"] = clamp(prev - 7.0)
                    issues.append(ComplianceIssue(
                        category="financial",
                        severity=get_severity_level(category_scores["financial"]),
                        description=f"Low unit rate coverage in BOQ (coverage={ur:.0%})",
                        recommendation="Include unit rates for most line items in BOQ"
                    ))

        # Safety: penalize if no emergency procedures
        if any(k in text_lower for k in ["safety", "protocol", "emergency"]):
            if "emergency" not in text_lower:
                prev = category_scores.get("safety", 0.0)
                category_scores["safety"] = clamp(prev - 5.0)
                issues.append(ComplianceIssue(
                    category="safety",
                    severity=get_severity_level(category_scores["safety"]),
                    description="Emergency procedures not specified",
                    recommendation="Document emergency procedures and drills"
                ))

        # Cost vs duration sanity check
        try:
            est_cost = float(document.get("estimated_cost") or 0) if document else 0.0
            duration = float(document.get("project_duration") or 0) if document else 0.0
            if est_cost > 1e8 and duration < 6:  # >10 crore, <6 months
                prev = category_scores.get("financial", 0.0)
                category_scores["financial"] = clamp(prev - 10.0)
                issues.append(ComplianceIssue(
                    category="financial",
                    severity=get_severity_level(category_scores["financial"]),
                    description="Estimated cost unusually high for very short duration",
                    recommendation="Revisit schedule and phasing relative to budget"
                ))
        except Exception:
            pass
    except Exception:
        # Non-fatal
        pass

    # Calculate overall compliance score
    overall_score = total_score / categories_checked if categories_checked > 0 else 0
    
    # Generate overall status
    overall_status = get_overall_status(overall_score)
    
    # Generate recommendations
    recommendations = generate_recommendations(issues)
    
    # Build audit details
    audit_details = {
        "finance_summary": finance_summary or {},
        "pages_with_environment": FinanceService().pages_with_keywords(pages, ["environment", "eia", "impact assessment"]) if pages else [],
        "pages_with_budget": FinanceService().pages_with_keywords(pages, ["boq", "bill of quantities", "budget"]) if pages else [],
    }

    return ComplianceResponse(
        document_id=input.document_id,
        compliance_score=overall_score,
        overall_status=overall_status,
        issues=issues,
        category_scores=category_scores,
        recommendations=recommendations,
        nlp_insights=nlp_insights,
        analysis_date=datetime.now().isoformat(),
        audit=audit_details
    )


@router.get("/audit/{document_id}")
async def export_compliance_audit(document_id: str, format: str = "json"):
    """
    Export compliance audit details derived from text and tables.
    format: json | csv | pdf (pdf returns HTML for client-side print)
    """
    db = get_db()
    try:
        obj_id = ObjectId(document_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid document ID format")

    document = await db.documents.find_one({"_id": obj_id})
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    extracted = document.get("extracted_info", {}) or {}
    pages = extracted.get("pages", []) or []
    tables = extracted.get("tables", []) or []
    text_value = extracted.get("text", "")
    fin = FinanceService().analyze_tables(tables)

    # Derive simple issues list (mirrors core checks)
    text_lower = (text_value or "").lower()
    issues = []
    if ("environment" in text_lower or "environmental" in text_lower) and ("eia" not in text_lower and "impact assessment" not in text_lower):
        issues.append({"rule_id": "EIA_REQUIRED", "category": "environmental", "severity": "high", "description": "Environmental section lacks EIA/impact assessment", "pages": FinanceService().pages_with_keywords(pages, ["environment", "eia", "impact assessment"])})
    if not any(k in text_lower for k in ["permit", "license", "licence", "clearance", "approval", "consent"]):
        if any(k in text_lower for k in ["regulatory", "compliance", "legal"]):
            issues.append({"rule_id": "REGULATORY_REFERENCES", "category": "regulatory", "severity": "medium", "description": "Regulatory approvals/clearances not referenced"})
    if not any(k in text_lower for k in ["irc", "morth", "is:", "bis", "standard"]):
        if any(k in text_lower for k in ["technical", "specification", "design", "standard"]):
            issues.append({"rule_id": "TECHNICAL_STANDARDS", "category": "technical", "severity": "medium", "description": "No reference to applicable technical standards"})
    if not fin.get("boq_found"):
        issues.append({"rule_id": "BOQ_PRESENT", "category": "financial", "severity": "high", "description": "BOQ tables not detected"})
    elif float(fin.get("unit_rate_coverage") or 0.0) < 0.6:
        issues.append({"rule_id": "UNIT_RATE_COVERAGE", "category": "financial", "severity": "medium", "description": f"Low unit rate coverage (coverage={float(fin.get('unit_rate_coverage') or 0.0):.0%})"})

    audit = {"finance_summary": fin, "issues": issues}

    if format.lower() == "json":
        return audit
    elif format.lower() == "csv":
        try:
            import io
            import csv
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["rule_id", "category", "severity", "description"])
            for it in issues:
                writer.writerow([it.get("rule_id"), it.get("category"), it.get("severity"), it.get("description")])
            return {
                "content_type": "text/csv",
                "content": buf.getvalue()
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"CSV export failed: {e}")
    elif format.lower() == "pdf":
        # Return simple HTML for client-side print-to-PDF
        rows = "".join([f"<tr><td>{it.get('rule_id')}</td><td>{it.get('category')}</td><td>{it.get('severity')}</td><td>{it.get('description')}</td></tr>" for it in issues])
        html = f"""
        <html><head><meta charset='utf-8'><title>Compliance Audit {document_id}</title></head>
        <body>
        <h1>Compliance Audit</h1>
        <p><b>Document:</b> {document_id}</p>
        <h2>Finance Summary</h2>
        <pre>{fin}</pre>
        <h2>Issues</h2>
        <table border='1' cellspacing='0' cellpadding='6'><thead><tr><th>Rule</th><th>Category</th><th>Severity</th><th>Description</th></tr></thead><tbody>{rows}</tbody></table>
        </body></html>
        """
        from fastapi.responses import HTMLResponse
        return HTMLResponse(content=html)
    else:
        raise HTTPException(status_code=400, detail="Unsupported format")

def get_severity_level(score: float) -> str:
    if score < 50:
        return "critical"
    elif score < 70:
        return "high"
    elif score < 90:
        return "medium"
    else:
        return "low"

def get_overall_status(score: float) -> str:
    if score >= 90:
        return "Compliant"
    elif score >= 70:
        return "Partially Compliant"
    elif score >= 50:
        return "Major Issues"
    else:
        return "Non-Compliant"

def get_recommendation(category: str, missing_items: List[str]) -> str:
    recommendations = {
        "safety": "Review and implement required safety measures",
        "environmental": "Complete environmental impact assessment",
        "financial": "Provide detailed financial documentation",
        "technical": "Address technical specification gaps",
        "regulatory": "Ensure all regulatory requirements are met"
    }
    return f"{recommendations.get(category, 'Address compliance gaps')}: {', '.join(missing_items)}"

def generate_recommendations(issues: List[ComplianceIssue]) -> List[str]:
    recommendations = []
    for issue in issues:
        if issue.severity in ["critical", "high"]:
            recommendations.append(f"Priority: {issue.recommendation}")
        else:
            recommendations.append(issue.recommendation)
    
    return recommendations if recommendations else ["All compliance requirements met"]
