# Roadmap

This roadmap translates the MDoNER problem statement into an actionable delivery plan from MVP to GA.

## Guiding principles
- Evidence-driven: ship smallest increments with measurable impact
- Human-centered: keep analysts and approvers in the loop
- Resilient-by-design: offline-first, observability, safe fallbacks

## Milestones

### M0 – Bootstrapping (Week 0)
- ✅ Backend test harness (pytest) and basic endpoints (health/docs)
- ✅ Pydantic v2 migration for settings and schemas
- ✅ Schemas for Users and DPR (enums, constraints)

### M1 – MVP Ingestion & Rules (Weeks 1–2)
- FileService: storage with size/type checks; safe temp dirs and cleanup
- PDFService: text extraction via pdfplumber/PyPDF2; OCR fallback flag
- DPR Upload API: persist metadata + extracted text; background task for heavy ops
- Rule-based checks: required sections, consistency checks (totals, durations)
- Auth: register/login, JWT, roles (user/analyst/admin)
- Tests: services mocked; endpoints verified

### M2 – Analysis & Risk v1 (Weeks 3–4)
- AnalysisService: completeness/compliance scoring with explainability
- RiskService: baseline model using heuristics + tabular features
- Reports API: structured JSON summaries and downloadable PDF
- Caching: Redis-backed caching for idempotent analysis
- Tests: fixtures for sample DPRs, golden outputs

### M3 – Multilingual & Quality (Weeks 5–6)
- Language detection; target-specific preprocessing (en/hi/as)
- i18n strings for backend messages and reports
- Add Ruff + mypy + pre-commit; coverage targets ≥80%
- Observability: request tracing, error budgets, metrics dashboards

### M4 – Offline & Integration (Weeks 7–8)
- Offline-first queue for uploads/analysis retries
- Sync adapter to MDoNER PMS (pull/push project updates)
- Webhooks for status updates; audit logging

### M5 – GA Hardening (Weeks 9+)
- Performance profiling; batch analysis
- Security review; secrets management; penetration testing fixes
- Documentation and handover

## Dependencies & Risks
- OCR performance variability → flag-based enable/disable + caching
- Data access for risk modeling → create synthetic dataset for initial model
- Infra dependencies (Mongo/Redis) → docker-compose with health checks

## Success criteria
- 60% reduction in manual review time (pilot cohort)
- ≥90% section detection accuracy on benchmark set
- False-positive risk flags < 10%
