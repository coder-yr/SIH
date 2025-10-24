# API Usage Guide

This guide shows example requests and responses for the main endpoints.

Base URL (dev): /api/v1

## Health
- GET /api/v1/health
- 200 response: { status, version, name, time, mongo, nlp, nltk }

## Compliance
- POST /api/v1/compliance
Request (minimal):
{
  "document_id": "DOC-123",
  "content": "...document text..."
}
Response (example):
{
  "document_id": "DOC-123",
  "analysis_date": "2025-10-06T10:00:00Z",
  "compliant": true,
  "categories": [
    { "name": "Structure", "score": 0.8, "status": "OK", "severity": "Low" }
  ],
  "missing_sections": []
}

## Risk
- POST /api/v1/risk
Request (text-only):
{
  "document_id": "DOC-123",
  "content": "budget overrun and delay without mitigation"
}
Response (example):
{
  "document_id": "DOC-123",
  "analysis_date": "2025-10-06T10:00:00Z",
  "risk_score": 0.62,
  "risk_level": "High Risk",
  "risk_factors": [ { "category": "Cost Overrun", "weight": 0.25, "score": 0.8, "description": "Critical risk of project cost exceeding budget" } ],
  "recommendations": ["Review and optimize budget allocation"],
  "nlp_insights": { "identified_risks": ["Financial risks"], "ml_probs": {"financial": 0.83} }
}

## Reports
- POST /api/v1/reports
Request:
{
  "document_id": "DOC-123",
  "content": "...document text..."
}
Response (example):
{
  "document_id": "DOC-123",
  "analysis_date": "2025-10-06T10:00:00Z",
  "executive_summary": "...",
  "sections": [ { "title": "Overview", "content": "..." } ],
  "recommendations": ["..."]
}
