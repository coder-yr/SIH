from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from app.core.config import settings

# NLP Service
from app.services.nlp_service import NLPService

router = APIRouter()
_db_client: Optional[AsyncIOMotorClient] = None

def _get_db():
    global _db_client
    if _db_client is None:
        _db_client = AsyncIOMotorClient(settings.MONGODB_URL)
    return _db_client[settings.MONGODB_DB]

class Section(BaseModel):
    title: str
    content: str
    score: float = Field(..., ge=0, le=100)
    findings: List[str]

class ReportInput(BaseModel):
    document_id: str
    text: Optional[str] = Field(None, description="Document text content for NLP analysis")
    data: Optional[Dict[str, Dict[str, Any]]] = Field(
        None,
        description="Analysis results by category",
        example={
            "risk": {
                "score": 0.75,
                "factors": ["High cost", "Environmental impact"]
            },
            "compliance": {
                "score": 85.5,
                "issues": ["Missing safety protocols"]
            },
            "technical": {
                "score": 90.0,
                "comments": ["Good methodology"]
            }
        }
    )

class ReportResponse(BaseModel):
    document_id: str
    generated_at: datetime
    executive_summary: str
    sections: List[Section]
    overall_score: float = Field(..., ge=0, le=100)
    recommendations: List[str]
    action_items: List[str]
    next_steps: List[str]
    nlp_insights: Optional[Dict[str, Any]] = None
    analysis_date: Optional[str] = None

# Create NLP service dependency
def get_nlp_service():
    return NLPService()

async def _build_report_response(input: ReportInput, nlp_service: NLPService) -> ReportResponse:
    # NLP insights dictionary
    nlp_insights = None
    
    # Process document text with NLP if provided
    if input.text:
        try:
            # Analyze document text
            doc_analysis = await nlp_service.analyze_document(input.text)
            
            # Generate summary from text
            summary = doc_analysis.get("summary", "")
            
            # Get technical feasibility assessment
            tech_assessment = nlp_service.assess_technical_feasibility(input.text)
            
            # Get financial viability assessment
            financial_assessment = nlp_service.assess_financial_viability(input.text)
            
            # Extract sections
            sections = doc_analysis.get("sections", {})
            
            # Generate report data based on NLP analysis
            if not input.data:
                input.data = {
                    "risk": {
                        "score": 0.5,  # Default risk score
                        "factors": []
                    },
                    "compliance": {
                        "score": 70.0,  # Default compliance score
                        "issues": []
                    },
                    "technical": {
                        "score": tech_assessment["score"] * 100,
                        "comments": tech_assessment["strengths"] + tech_assessment["weaknesses"]
                    }
                }
                
                # Add risk factors from NLP analysis
                for factor in tech_assessment["weaknesses"]:
                    input.data["risk"]["factors"].append(factor)
                
                # Add compliance issues
                if "compliance" in sections:
                    input.data["compliance"]["score"] = 85.0
                else:
                    input.data["compliance"]["issues"].append("Missing compliance section")
            
            # Store NLP insights
            nlp_insights = {
                "summary": summary,
                "keywords": doc_analysis["keywords"][:10],
                "sentiment": doc_analysis["sentiment"],
                "topics": [topic["topic"] for topic in doc_analysis.get("topics", [])[:5]],
                "technical_strengths": tech_assessment["strengths"],
                "technical_weaknesses": tech_assessment["weaknesses"],
                "financial_strengths": financial_assessment["strengths"],
                "financial_weaknesses": financial_assessment["weaknesses"]
            }
            
        except Exception as e:
            # Log error but continue with manual data
            print(f"Error in NLP analysis: {str(e)}")
    
    # If no data after NLP analysis, use default values
    if not input.data:
        input.data = {
            "risk": {"score": 0.5, "factors": ["Default risk factor"]},
            "compliance": {"score": 70.0, "issues": ["Default compliance issue"]},
            "technical": {"score": 80.0, "comments": ["Default technical comment"]}
        }
    
    # Extract scores and findings from input data
    risk_data = input.data.get("risk", {})
    compliance_data = input.data.get("compliance", {})
    technical_data = input.data.get("technical", {})
    
    # Calculate overall score (weighted average)
    weights = {"risk": 0.3, "compliance": 0.4, "technical": 0.3}
    overall_score = (
        (1 - risk_data.get("score", 0)) * weights["risk"] * 100 +  # Convert risk to success
        compliance_data.get("score", 0) * weights["compliance"] +
        technical_data.get("score", 0) * weights["technical"]
    )
    
    # Generate sections
    sections = [
        Section(
            title="Risk Assessment",
            content=generate_risk_content(risk_data),
            score=(1 - risk_data.get("score", 0)) * 100,  # Convert risk to success score
            findings=risk_data.get("factors", [])
        ),
        Section(
            title="Compliance Analysis",
            content=generate_compliance_content(compliance_data),
            score=compliance_data.get("score", 0),
            findings=compliance_data.get("issues", [])
        ),
        Section(
            title="Technical Evaluation",
            content=generate_technical_content(technical_data),
            score=technical_data.get("score", 0),
            findings=technical_data.get("comments", [])
        )
    ]
    
    # Generate executive summary
    executive_summary = generate_executive_summary(overall_score, sections)
    
    # Generate recommendations and action items
    recommendations = generate_recommendations(sections)
    action_items = generate_action_items(sections)
    next_steps = generate_next_steps(overall_score, sections)
    
    return ReportResponse(
        document_id=input.document_id,
        generated_at=datetime.now(),
        executive_summary=executive_summary,
        sections=sections,
        overall_score=overall_score,
        recommendations=recommendations,
        action_items=action_items,
        next_steps=next_steps,
        analysis_date=datetime.now().isoformat()
    )

@router.post("", response_model=ReportResponse)
@router.post("/", response_model=ReportResponse)
async def generate_report(input: ReportInput, nlp_service: NLPService = Depends(get_nlp_service)):
    return await _build_report_response(input, nlp_service)

@router.get("/{document_id}", response_model=ReportResponse)
async def get_report_for_document(document_id: str, nlp_service: NLPService = Depends(get_nlp_service)):
    """Generate a report for a stored document by ID using its extracted text.

    This aligns with the frontend's GET /reports/{document_id} call.
    """
    if not ObjectId.is_valid(document_id):
        raise HTTPException(status_code=400, detail="Invalid document ID format")

    db = _get_db()
    document = await db.documents.find_one({"_id": ObjectId(document_id)})
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    extracted = document.get("extracted_info", {}) or {}
    text_value = extracted.get("text") or None
    if not text_value:
        try:
            pages = extracted.get("pages") or []
            if isinstance(pages, list) and pages:
                text_value = "\n".join([p.get("text", "") for p in pages if isinstance(p, dict)]) or None
        except Exception:
            text_value = None

    report_input = ReportInput(document_id=document_id, text=text_value)
    return await _build_report_response(report_input, nlp_service)

@router.post("/export", response_class=HTMLResponse)
async def export_report_html(input: ReportInput, nlp_service: NLPService = Depends(get_nlp_service)):
    """Generate a printable HTML report that can be saved as PDF by the client."""
    report = await _build_report_response(input, nlp_service)
    # Simple HTML rendering (inline styles for portability)
    def esc(s: str) -> str:
        try:
            import html
            return html.escape(s)
        except Exception:
            return s

    sections_html = "".join([
        f"<section style='margin-bottom:16px'>"
        f"<h2 style='margin:8px 0'>{esc(sec.title)}</h2>"
        f"<p style='white-space:pre-wrap'>{esc(sec.content)}</p>"
        f"<p><b>Score:</b> {sec.score:.1f}%</p>"
        f"<ul>{''.join([f'<li>{esc(f)}</li>' for f in sec.findings])}</ul>"
        f"</section>"
        for sec in report.sections
    ])

    recommendations_html = "".join([f"<li>{esc(r)}</li>" for r in report.recommendations])
    actions_html = "".join([f"<li>{esc(a)}</li>" for a in report.action_items])
    next_steps_html = "".join([f"<li>{esc(n)}</li>" for n in report.next_steps])

    html = f"""
    <!doctype html>
    <html>
    <head>
        <meta charset='utf-8' />
        <title>DPR Report - {esc(report.document_id)}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 24px; color: #222; }}
            header {{ border-bottom: 1px solid #ddd; margin-bottom: 16px; padding-bottom: 8px; }}
            .meta {{ color: #555; font-size: 0.9em; }}
            h1 {{ margin: 0; }}
        </style>
    </head>
    <body>
        <header>
            <h1>DPR Consolidated Report</h1>
            <div class='meta'>
                <div><b>Document:</b> {esc(report.document_id)}</div>
                <div><b>Generated:</b> {report.generated_at.isoformat()}</div>
                <div><b>Overall Score:</b> {report.overall_score:.1f}%</div>
            </div>
        </header>

        <section>
            <h2>Executive Summary</h2>
            <pre style='white-space:pre-wrap'>{esc(report.executive_summary)}</pre>
        </section>

        {sections_html}

        <section>
            <h2>Recommendations</h2>
            <ul>{recommendations_html}</ul>
        </section>
        <section>
            <h2>Action Items</h2>
            <ul>{actions_html}</ul>
        </section>
        <section>
            <h2>Next Steps</h2>
            <ul>{next_steps_html}</ul>
        </section>
        </body>
        </html>
    """
    # Let the browser handle "Print to PDF"; frontend can open in new tab or download
    return HTMLResponse(content=html)

def generate_risk_content(risk_data: Dict) -> str:
    risk_score = risk_data.get("score", 0)
    risk_level = get_risk_level(risk_score)
    factors = risk_data.get("factors", [])
    
    return (
        f"The project has a {risk_level} risk profile with a risk score of {risk_score*100:.1f}%. "
        f"Key risk factors identified: {', '.join(factors)}."
    )

def generate_compliance_content(compliance_data: Dict) -> str:
    score = compliance_data.get("score", 0)
    status = "Compliant" if score >= 90 else "Partially Compliant" if score >= 70 else "Non-Compliant"
    issues = compliance_data.get("issues", [])
    
    # Construct the issues message correctly
    if not issues:
        issues_message = "No compliance issues found."
    else:
        issues_message = f"Key issues: {', '.join(issues)}"
    
    return (
        f"The project is currently {status} with a compliance score of {score:.1f}%. "
        f"{issues_message}"
    )

def generate_technical_content(technical_data: Dict) -> str:
    score = technical_data.get("score", 0)
    comments = technical_data.get("comments", [])
    
    # Construct the comments message correctly
    if not comments:
        comments_message = "No technical comments."
    else:
        comments_message = f"Technical findings: {', '.join(comments)}"
    
    return (
        f"Technical evaluation shows a score of {score:.1f}%. "
        f"{comments_message}"
    )

def get_risk_level(score: float) -> str:
    if score >= 0.8:
        return "Critical"
    elif score >= 0.6:
        return "High"
    elif score >= 0.4:
        return "Moderate"
    else:
        return "Low"

def generate_executive_summary(overall_score: float, sections: List[Section]) -> str:
    status = "Excellent" if overall_score >= 90 else "Good" if overall_score >= 70 else "Needs Improvement"
    summary_points = [section.findings[0] for section in sections if section.findings]
    
    return (
        f"Project Overview: {status} ({overall_score:.1f}%)\n\n"
        f"Key Findings:\n- " + "\n- ".join(summary_points)
    )

def generate_recommendations(sections: List[Section]) -> List[str]:
    recommendations = []
    for section in sections:
        if section.score < 90:
            recommendations.extend([
                f"Improve {section.title.lower()}: {finding}"
                for finding in section.findings
            ])
    return recommendations if recommendations else ["Maintain current performance levels"]

def generate_action_items(sections: List[Section]) -> List[str]:
    action_items = []
    for section in sections:
        if section.score < 70:
            action_items.append(f"Priority: Address {section.title.lower()} issues")
        elif section.score < 90:
            action_items.append(f"Review and improve {section.title.lower()}")
    return action_items if action_items else ["Monitor and maintain performance"]

def generate_next_steps(overall_score: float, sections: List[Section]) -> List[str]:
    steps = []
    if overall_score < 70:
        steps.append("Schedule immediate review meeting")
        steps.append("Develop improvement action plan")
    elif overall_score < 90:
        steps.append("Review areas for improvement")
        steps.append("Set timeline for addressing issues")
    else:
        steps.append("Maintain documentation")
        steps.append("Schedule regular review")
    return steps
