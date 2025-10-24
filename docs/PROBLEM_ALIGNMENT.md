# Problem-Statement Alignment

This document maps the MDoNER problem statement to concrete system capabilities, with current progress and next actions.

## Context
MDoNER receives diverse DPRs; manual review is slow and inconsistent. Goal: AI-assisted DPR evaluation with risk prediction, multilingual support, offline use, and integration to existing systems.

## Capability Map

1. Ingestion & Preprocessing
   - Accept PDF/text DPRs, validate size/type, extract text
   - Status: Upload API scaffolded; PDF extraction service placeholder (next)
   - Next: Implement `FileService` and `PDFService` with OCR fallback; queue for heavy tasks

2. NLP-driven Assessment
   - Completeness checks, guideline compliance, inconsistencies
   - Status: Schemas defined; mock endpoints and tests in place
   - Next: Define rule-based checks + ML models for section detection; persist results

3. Risk Prediction
   - Predict cost/timeline/environment/resource/technical risks and overall score
   - Status: Endpoint stubbed; schema for risk results present in models
   - Next: Baseline model using tabular features; later fine-tune transformer classifiers

4. Scoring & Reporting
   - Aggregate scores; generate analyst-friendly summaries and recommendations
   - Status: Analysis/Risk schemas prepared
   - Next: Report generation endpoint with templated outputs (PDF/JSON)

5. Multilingual Support
   - Support English/Hindi/Assamese UI; text processing with language detection
   - Status: Frontend i18n configured; backend language fields in settings
   - Next: Language detection in preprocessing; model selection per language

6. Offline Support
   - Local-first queues; cached model weights; resumable uploads
   - Status: Not started
   - Next: Add caching layer + retries; background workers; document sync protocol

7. Security & Auth
   - JWT auth, RBAC roles (user/analyst/admin)
   - Status: Router stubs + user schemas; DB models present
   - Next: Implement auth endpoints, password hashing, token issuance, role guards

8. Integration
   - APIs to sync with project management systems
   - Status: API router structured
   - Next: Define integration adapters + webhooks

## Quality & Testing
- Backend tests: 16 passing (schemas, basic endpoints, mock upload/analysis)
- Next: Migrate mock tests to hit real services with dependency injection and mocks

## Immediate Priorities (MVP)
- Implement File/PDF services with safe mocks and tests
- Auth: register/login, JWT, role checks
- Real DPR upload storing metadata and extracted text
- Basic rule-based completeness/compliance checks
- Simple risk heuristic (baseline)

## KPIs
- Automated review time ↓ 60%
- Consistency score ↑ 40%
- False-positive rate in risk flags < 10%
