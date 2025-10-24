# Product Requirements Document (PRD)

## 1. Overview

Product: DPR Assessment System

Purpose: A web application that ingests Detailed Project Reports (DPRs) and generates automated analyses: compliance checks, risk assessment, and consolidated reports. It supports uploading documents, running NLP-assisted evaluations, and presenting actionable insights to different stakeholder groups.

Primary Users:
- Proposal Authors (upload, check compliance before submission)
- Reviewers/Evaluators (assess risk/compliance, request clarifications)
- Project Managers (track portfolio status, mitigate risks)
- Admins (manage users, configuration, and integrations)

Success Criteria:
- 95%+ of uploads process successfully without manual intervention
- <3s P50 response for analyses on typical DPR size
- Risk/compliance outputs vary appropriately by content (no static defaults)
- Zero P0 crashing UI issues across supported browsers

## 2. Goals and Non-Goals

Goals:
- Provide quick, reliable compliance analysis of DPRs
- Provide risk scoring with mitigation insights
- Generate consolidated, readable reports with recommendations
- Support secure, role-based access
- Offer dev-friendly APIs and a responsive UI

Non-Goals:
- Replace human decision-making entirely
- Perform legal certification of compliance
- Provide deep domain-specific simulations beyond text analysis

## 3. User Stories

- As an Author, I can upload a DPR and get compliance results showing missing sections and severity.
- As a Reviewer, I can view risk assessments highlighting financial, schedule, and regulatory risks with mitigation status.
- As a PM, I can see a summary dashboard of documents, statuses, and last analysis dates.
- As an Admin, I can manage users and configure allowed origins for CORS.
- As a Developer, I can call documented APIs for compliance, risk, and reports, with stable schemas.

## 4. Functional Requirements

4.1 Authentication & Authorization
- Users can sign in (username/email + password); roles: admin, reviewer, author
- Session management (JWT or server sessions)
- Role-based access to routes and admin features

4.2 Document Management
- Upload DPR files (PDF, DOCX); extract text
- Store metadata: document_id, uploaded_by, created_at, project_type, state
- Retrieve document list and details

4.3 Compliance Analysis
- Endpoint: POST /api/v1/compliance
- Input: { document_id? string, text? string, content? string, data?: object }
- Output: compliant boolean, categories with scores/severity, missing sections, document_id, analysis_date
- Accept both trailing and non-trailing slash paths

4.4 Risk Assessment
- Endpoint: POST /api/v1/risk
- Input: { document_id? string, text? string, content? string }
- Output: overall score (0-1), identified_risks[], missing_assessments[], has_mitigation boolean, factors map, document_id, analysis_date
- Varies by content and recognizes mitigation phrases

4.5 Consolidated Reports
- Endpoint: POST /api/v1/reports
- Input: { document_id? string, text? string, content? string }
- Output: executive summary, sections[], recommendations[], analysis_date

4.6 Frontend UI
- Upload page for DPRs with progress
- Analysis view cards for Compliance, Risk, and Full Report
- Detail view: show categories, scores, mitigation hints
- Handle missing/optional fields gracefully; no runtime crashes on undefined

4.7 Admin & Configuration
- Manage users and roles
- Configure CORS allowed origins
- Optional: cache layer (Redis) for responses

## 5. Non-Functional Requirements

- Performance: P50 <3s, P95 <8s on typical DPR (~20-50 pages)
- Reliability: 99.5% monthly availability target
- Security: OWASP ASVS L1; hashed passwords; least-privilege DB access
- Privacy: Do not expose documents across tenants/users without permission
- Observability: Structured logs; request tracing IDs; error tracking
- Compatibility: Latest Chrome/Edge/Firefox; Windows dev environment

## 6. APIs

6.1 Compliance
- POST /api/v1/compliance
- Request: { document_id? string, text? string, content? string, data?: object }
- Response:
  {
    document_id?: string,
    analysis_date: string,
    compliant: boolean,
    categories: Array<{ name: string, score: number, status: string, severity: string }>,
    missing_sections: string[]
  }

6.2 Risk
- POST /api/v1/risk
- Request: { document_id? string, text? string, content? string }
- Response:
  {
    document_id?: string,
    analysis_date: string,
    overall_risk_score: number,
    identified_risks: string[],
    missing_assessments: string[],
    has_mitigation: boolean,
    factors: Record<string, number>
  }

6.3 Reports
- POST /api/v1/reports
- Request: { document_id? string, text? string, content? string }
- Response:
  {
    document_id?: string,
    analysis_date: string,
    executive_summary: string,
    sections: Array<{ title: string, content: string }>,
    recommendations: string[]
  }

## 7. Data Model (Conceptual)

- User: { _id, email, username, role, password_hash, created_at }
- DPRDocument: { _id, uploaded_by, project_type, state, status, created_at }
- Analysis: { _id, document_id, overall_score, categories[], analyzed_by, created_at }
- RiskAssessment: { _id, document_id, overall_risk_score, factors, identified_risks[], has_mitigation, created_at }

## 8. UX and UI Requirements

- Responsive design with clear cards for each analysis type
- Show analysis_date and document_id on cards/details
- Indicate when fields are unavailable instead of crashing
- Provide download/export of consolidated report (PDF) [Nice-to-have]

## 9. System Architecture

- Frontend: React + Vite + TS; dev proxy /api -> backend; axios services
- Backend: FastAPI + Uvicorn; MongoDB (motor); Redis optional; NLP services (spaCy, NLTK, HF transformers) with graceful fallbacks
- CORS: configured; endpoints support both /path and /path/

## 10. Acceptance Criteria

- CORS preflight and actual calls to /api/v1/compliance and /api/v1/risk succeed from the frontend domain (200 + correct headers)
- Risk endpoint produces different scores for clearly different texts, and respects mitigation phrases
- Compliance endpoint doesn’t 500 when data is missing; returns safe defaults
- Frontend report cards render without type errors or crashes even if some fields are missing
- /api/v1/reports returns structured content with an executive summary and at least 2 sections

## 11. Milestones

- M1: Backend endpoints stable (compliance, risk, reports) + CORS correct
- M2: Frontend integration complete with proxy; UI guards in place
- M3: NLP fallbacks and variability confirmed; basic admin config
- M4: Performance tuning and report export

## 12. Risks and Mitigations

- NLP assets missing or slow → Provide fallbacks; cache results
- Trailing slash redirects breaking CORS → Dual-route handlers
- Schema drift vs frontend → Align response fields; optional typing
- Static risk outputs → Regex + heuristic paths when models unavailable; dynamic factor mapping

## 13. Open Questions

- Authentication mechanism final choice (JWT vs session) and rollout
- Role-specific UI differences (e.g., reviewer annotations)
- Multi-tenant boundaries and authorizations across organizations
